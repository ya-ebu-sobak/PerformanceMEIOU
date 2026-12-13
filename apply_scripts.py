import os, sys, re, glob, shutil, time, multiprocessing, runpy, traceback

__all__ = [ 'compile' ]

py_block = re.compile('\\#.*\".*?\".*')
py_string = re.compile('".*?"', re.DOTALL)
py_string2 = re.compile('#.*')
py_string3 = re.compile('(\\[\\[[\\w&$]*\\]|\\^\\^[\\w&$]*\\^|[\\>\\<\\!\\=]+|[\\{\\}\\]^])')

script_build_path = 'build_workspace'

# Compile these effects once for EU4. Inlining slot moves into every caller
# would duplicate hundreds of variable assignments at each insertion.
noinline = {
	os.path.join('src', 'common', 'scripted_effects', 'SYS-ProdSort.txt'),
}


def log(*args, **kwargs):
	"""Печать с гарантированным flush, чтобы лог не терялся при падении/мультипроцессе."""
	print(*args, **kwargs, flush=True)


# Флаг для подавления варнингов в воркерах (см. load_scripts(quiet=True)).
_suppress_warnings = False

def _warn(*args, **kwargs):
	if not _suppress_warnings:
		log(*args, **kwargs)


# ---------------------------------------------------------------------------
# Диагностика баланса { }: находит конкретные строки в файле, где баланс
# впервые ушёл в минус, плюс итог на EOF. На нормальных файлах — молчит.
# ---------------------------------------------------------------------------

def find_brace_problems(path, limit=5):
	"""Возвращает список проблемных строк: только моменты, когда баланс
	{ } уходит НИЖЕ предыдущего минимума (0 -> -1 -> -2 ...), плюс запись
	('EOF', описание, balance), если в конце файла баланс не сошёлся.
	Комментарии # и строки "..." грубо вырезаются, чтобы не считать их."""
	problems = []
	balance = 0
	min_balance = 0
	try:
		with open(path, encoding='ISO-8859-1') as f:
			for lineno, raw_line in enumerate(f, 1):
				line = re.sub(r'#.*', '', raw_line)
				line = re.sub(r'"[^"]*"', '', line)
				delta = line.count('{') - line.count('}')
				if delta == 0:
					continue
				balance += delta
				if balance < min_balance:
					min_balance = balance
					problems.append((lineno, raw_line.rstrip(), balance))
					if len(problems) >= limit:
						break
	except Exception:
		return problems
	if balance != 0:
		problems.append(('EOF', f'итоговый баланс {balance:+d} (open−close)', balance))
	return problems


def show_problems(path):
	"""Печатает ТОЛЬКО проблемные точки. На нормальных файлах — ничего."""
	problems = find_brace_problems(path)
	if not problems:
		return
	for item in problems:
		lineno, text, balance = item
		if lineno == 'EOF':
			_warn(f"  > {path} :: {text}")
		else:
			# обрезаем длинные строки, чтобы не засирать лог
			short = text if len(text) <= 160 else text[:157] + '...'
			_warn(f"  > {path} :: строка {lineno} (баланс {balance:+d}): {short}")


# ---------------------------------------------------------------------------
# Парсер
# ---------------------------------------------------------------------------

def parse_block(block):
	block = py_block.sub('', block)
	strings = py_string.findall(block)
	block = py_string.sub(' %s ', block)
	block = py_string2.sub('\n', block)
	block = py_string3.sub(r' \1 ', block)
	block = block.strip()

	if block:
		block = re.split('\\s+', block)

		if strings:
			i = 0
			for ii in range(len(block)):
				if block[ii] == '%s':
					block[ii] = strings[i]
					i += 1

		return block
	else:
		return []


def parse_file(path):
	try:
		return _parse_file(path)
	except Exception as e:
		raise RuntimeError(f"{path}: {type(e).__name__}: {e}") from e


def _parse_file(path):
	with open(path, encoding='ISO-8859-1') as f:
		file = list()
		stack = [file]
		rhs = False

		tokens = parse_block(f.read())
		for idx, token in enumerate(tokens):
			try:
				if token == '=' or token == '>' or token == '<' or token == '>=' or token == '<=' or token == '==' or token == '!=':
					rhs = True
					stack[-1][-1] = [stack[-1][-1], token]
					stack.append(stack[-1][-1])
				elif token == '{':
					stack[-1].append(list())
					if rhs:
						rhs = False
						stack.append(stack.pop()[-1])
					else:
						stack.append(stack[-1][-1])
				elif token == '}' or token == ']' or token == '^':
					if len(stack) > 1:
						stack.pop()
					else:
						_warn(f"[WARN] unmatched {token!r} в {path} (токен #{idx}) — пропускаю")
						show_problems(path)
					rhs = False
				elif '[[' in token or '^^' in token:
					stack[-1].append([token[1:], list()])
					stack.append(stack[-1][-1][1])
				else:
					if not stack:
						raise RuntimeError(f"пустой стек на токене #{idx} {token!r}")
					stack[-1].append(token)
					if rhs:
						rhs = False
						if len(stack) > 1:
							stack.pop()
						else:
							raise RuntimeError(f"pop опустошил стек на токене #{idx} {token!r}")
			except (IndexError, TypeError):
				_warn(f"[PARSE ERROR] {path} (токен #{idx} {token!r})")
				show_problems(path)
				raise

		if len(stack) != 1:
			_warn(f"[WARN] {path}: скобки не сбалансированы на EOF, глубина стека={len(stack)}")
			show_problems(path)

		return file


def apply_macro(file, macros, check=[False]):
	out = list()
	for f in file:
		if f and type(f) == type(list()):
			if f[0].count('^') == 2:
				check[0] = True
				name = f[0][1:-1]
				for foo in [expand_macro(f[1], f'&{name}&', item) for item in macros[name]]:
					out.extend(foo)
			else:
				out.append(apply_macro(f, macros, check))
		else:
			out.append(f)
	return out


def expand_macro(content, name, item):
	out = list()
	for c in content:
		if type(c) == type(list()):
			out.append(expand_macro(c, name, item))
		else:
			out.append(c.replace(name, item))
	return out


def apply_script(file, scripts, check=[False]):
	out = list()
	for f in file:
		if f[0] in scripts:
			check[0] = True
			if f[2] == 'yes':
				out.extend(apply_paras(scripts[f[0]], []))
			elif f[2] == 'no':
				out.append(['NOT', '=', apply_paras(scripts[f[0]], [])])
			else:
				out.extend(apply_paras(scripts[f[0]], f[2]))
		elif type(f[2]) != type(list()) or not f[2] or type(f[2][0]) != type(list()):
			out.append(f)
		else:
			out.append([f[0], f[1], apply_script(f[2], scripts, check)])
	return out


def apply_paras(script, paras):
	out = list()

	if len(script) and all(type(part) == str and part != '=' for part in script):
		result = list(script)
		for para in paras:
			name, _, value = para
			placeholder = f'${name}$'
			if isinstance(value, list):
				new_result = []
				for t in result:
					if isinstance(t, str) and placeholder in t:
						parts = t.split(placeholder)
						for i, p in enumerate(parts):
							if p:
								new_result.append(p)
							if i < len(parts) - 1:
								new_result.extend(value)
					else:
						new_result.append(t)
				result = new_result
			else:
				result = [t.replace(placeholder, value) if isinstance(t, str) else t
						  for t in result]
		if all(isinstance(t, str) for t in result):
			return [' '.join(result)]
		return result

	for section in script:
		if isinstance(section, str):
			if '$' in section:
				handled = False
				for para in paras:
					if section == f'${para[0]}$':
						if isinstance(para[2], list):
							out.extend(para[2])
						else:
							out.append(para[2])
						handled = True
						break
				if not handled:
					s = section
					for para in paras:
						if isinstance(para[2], str):
							s = s.replace(f'${para[0]}$', para[2])
					out.append(s)
			else:
				out.append(section)
			continue

		if '[' in section[0]:
			for para in paras:
				if section[0][1:-1] == para[0]:
					out.extend(apply_paras(section[1], paras))
					break
		else:
			outout = list()
			for part in section[:2]:
				if '$' in part:
					foo = str(part)
					for para in paras:
						if isinstance(para[2], str):
							foo = foo.replace(f'${para[0]}$', para[2])
					outout.append(foo)
				else:
					outout.append(part)

			if type(section[2]) != type(list()):
				if '$' in section[2]:
					foo = str(section[2])
					for para in paras:
						if isinstance(para[2], str):
							foo = foo.replace(f'${para[0]}$', para[2])
					outout.append(foo)
				else:
					outout.append(section[2])
			else:
				outout.append(apply_paras(section[2], paras))

			out.append(outout)

	return out


def reconstruct(file, t=''):
	txt = ''
	for f in file:
		if f:
			if len(f) == 3 and type(f[0]) != type(list()) and type(f[1]) != type(list()):
				if type(f[2]) == type(list()):
					tail = ''
					if f[2]:
						if type(f[2][0]) != type(list()):
							tail = ' '.join(f[2])
						else:
							tail = '\n%s%s' % (reconstruct(f[2], t + '\t'), t)
					txt += '%s%s %s { %s}\n' % (t, f[0], f[1], tail)
				else:
					txt += '%s%s %s %s\n' % (t, f[0], f[1], f[2])
			elif len(f) == 2 and type(f[0]) != type(list()):
				txt += '%s[%s\n%s%s]\n' % (t, f[0], reconstruct(f[1], t + '\t'), t)
	return txt


def reconstruct_compressed(file):
	txt = ''
	for f in file:
		if f:
			if len(f) == 3 and type(f[0]) != type(list()) and type(f[1]) != type(list()):
				if type(f[2]) == type(list()):
					tail = ''
					if f[2]:
						if type(f[2][0]) != type(list()):
							tail = ' '.join(f[2])
						else:
							tail = '%s' % (reconstruct_compressed(f[2]))
					txt += '%s%s{%s}' % (f[0], f[1], tail)
				else:
					txt += '%s%s%s ' % (f[0], f[1], f[2])
			elif len(f) == 2 and type(f[0]) != type(list()):
				txt += '[%s%s]' % (f[0], reconstruct_compressed(f[1]))
	return txt


def apply_script_to_decision(file, scripts, check):
	out = list()
	for decisions in file:
		foo = [decisions[0], decisions[1], []]
		for decision in decisions[2]:
			foo[2].append([decision[0], decision[1], apply_script(decision[2], scripts, check)])
		out.append(foo)
	return out


scripts = dict()


def load_scripts(quiet=False):
	"""quiet=True — подавляет вывод (для воркеров на Windows, где load_scripts
	вызывается из каждого процесса). Флаг _suppress_warnings действует только
	на время этой функции, дальше восстанавливается."""
	global _suppress_warnings
	old_suppress = _suppress_warnings
	_suppress_warnings = quiet
	_log = (lambda *a, **kw: None) if quiet else log
	try:
		tmp = dict()

		for path in glob.iglob(os.path.join('src', 'common', 'scripted_effects', '*.txt')):
			if path in noinline:
				continue
			parsed = parse_file(path)
			for script in parsed:
				tmp[script[0]] = script[2]

		for path in glob.iglob(os.path.join('src', 'common', 'scripted_triggers', '*.txt')):
			parsed = parse_file(path)
			for script in parsed:
				if len(script[2]) > 1 and type(script[2]) == type(list()) and not path.endswith('00-triggers.txt'):
					tmp[script[0]] = [['AND', '=', script[2]]]
				else:
					tmp[script[0]] = script[2]

		for path in glob.iglob(os.path.join('src', 'customizable_localization', '*.script')):
			parsed = parse_file(path)
			for script in parsed:
				tmp[script[0]] = script[2]

		scripts.clear()
		scripts.update(tmp)
		_log(f'[load_scripts] загружено {len(scripts)} скриптов')
	finally:
		_suppress_warnings = old_suppress


decisionpath = os.path.join('src', 'decisions')
def compile_file(path, compress):
	if not scripts:
		load_scripts(quiet=True)   # в воркере — без спама
	file = parse_file(path)
	check = [True]
	while check[0]:
		check[0] = False
		if path.startswith(decisionpath):
			file = apply_script_to_decision(file, scripts, check)
		else:
			file = apply_script(file, scripts, check)
	if path.startswith(script_build_path + os.sep):
		relpath = os.path.relpath(path, script_build_path)
	else:
		relpath = os.path.relpath(path, 'src')
	buildpath = os.path.join('build', relpath)
	os.makedirs(os.path.dirname(buildpath), exist_ok=True)
	with open(buildpath, 'w', encoding='ISO-8859-1') as f:
		if compress:
			f.write(reconstruct_compressed(file))
		else:
			f.write(reconstruct(file))


def compile_and_save_uncompressed(path):
	try:
		compile_file(path, False)
		return (path, None)
	except Exception:
		return (path, traceback.format_exc())


def compile_and_save_compressed(path):
	try:
		compile_file(path, True)
		return (path, None)
	except Exception:
		return (path, traceback.format_exc())


def link_file(filepath, destpath):
	os.makedirs(os.path.dirname(destpath), exist_ok=True)
	if os.path.exists(destpath):
		return
	try:
		os.link(filepath, destpath)
	except OSError:
		shutil.copy2(filepath, destpath)


def compile(compress=False, parse_init=True, debug=False):
	start = time.time()
	log('=== Build started ===')

	parse = [
		'common',
		'customizable_localization',
		'decisions',
		'dlc_metadata',
		'events',
		'hints',
		'history',
		'localisation',
		'missions',
		'music'
	]

	link = [
		[ 'common', 'custom_gui' ],
		[ 'common', 'graphicalculturetype.txt' ],
		[ 'common', 'ages' ],
		[ 'common', 'bookmarks' ],
		[ 'common', 'countries' ],
		[ 'common', 'country_colors' ],
		[ 'common', 'country_tags' ],
		[ 'common', 'cultures' ],
		[ 'common', 'event_modifiers' ],
		[ 'common', 'opinion_modifiers' ],
		[ 'common', 'province_names' ],
		[ 'common', 'scripted_triggers' ],
		[ 'common', 'scripted_effects' ],
		[ 'common', 'static_modifiers' ],
		[ 'common', 'tradenodes' ],
		[ 'common', 'units' ],
		[ 'customizable_localization', 'DISP-Trade_Bought.txt' ],
		[ 'customizable_localization', 'DISP-Trade_Bought_2.txt' ],
		[ 'customizable_localization', 'DISP-Trade_Bought_3.txt' ],
		[ 'customizable_localization', 'DISP-Trade_Sold.txt' ],
		[ 'customizable_localization', 'DISP-Trade_Sold_2.txt' ],
		[ 'customizable_localization', 'DISP-Trade_Sold_3.txt' ],
		[ 'events', 'SYS-CensusDisplay.txt' ],
		'gfx',
		[ 'history', 'countries' ],
		'interface',
		'map',
		'descriptor.mod',
		'thumbnail.png',
		'meiou.txt',
		'checksum_manifest.txt',
		'savefile_cleaner.py'
	]

	if not parse_init:
		link.extend([
			[ 'events', '00-POP_Init-0.txt' ],
			[ 'events', '00-POP_Init-1.txt' ],
			[ 'events', '00-POP_Init-2.txt' ]
		])

	parse = [ os.path.join( *p ) if type( p ) is list else p for p in parse ]
	link = [ os.path.join( *p ) if type( p ) is list else p for p in link ]

	def check_path_link ( path ):
		if os.path.join('src', path) in noinline:
			return False
		for p in link:
			if path.startswith( p ):
				return True
		return False

	def check_path_parse ( path ):
		for p in parse:
			if path.startswith( p ):
				return not check_path_link( path )
		return False

	log( 'Clearing build directory...' )
	if ( os.path.exists( 'build' ) ):
		shutil.rmtree( 'build' )
	if os.path.exists( script_build_path ):
		shutil.rmtree( script_build_path )

	log( 'Running build scripts...' )
	for script in glob.glob( os.path.join( 'src', 'build_scripts', '*.py' ) ):
		log(f'  -> {script}')
		runpy.run_path( script, { "outdir": script_build_path }, '__build__' )

	log( 'Reading file tree...' )

	parsepaths = []
	linkpaths = []

	files = glob.glob( os.path.join( 'src', '**' ), recursive=True )
	if not script_build_path.startswith( 'src' ):
		files += glob.glob( os.path.join( script_build_path, '**' ), recursive=True )
	for path in files:
		if os.path.isfile( path ):
			if path.startswith( os.path.join( script_build_path + os.sep ) ):
				relpath = os.path.relpath( path, script_build_path )
			else:
				relpath = os.path.relpath( path, 'src' )
			if check_path_parse( relpath ):
				if relpath.endswith( '.txt' ):
					parsepaths.append( path )
				else:
					linkpaths.append( path )
			elif check_path_link( relpath ):
				linkpaths.append( path )

	log(f'Files to parse: {len(parsepaths)}, files to link: {len(linkpaths)}')

	if 'fork' in multiprocessing.get_all_start_methods():
		multiprocessing.set_start_method('fork')
	log( 'Loading scripts (pre-pool)...' )
	load_scripts()   # в главном процессе — с показом проблем (один раз)

	file_count = len(parsepaths)
	log(f"Compiling {file_count} files...")
	if debug:
		log(f"DEBUG: Compiling sequentially (slower) — каждый файл логируется")
	log(f'0% done', end='')

	failed = []

	if not debug:
		with multiprocessing.Pool() as pool:
			if compress:
				compiled_files_it = pool.imap_unordered(compile_and_save_compressed, parsepaths, max(1, round(file_count/1000)))
			else:
				compiled_files_it = pool.imap_unordered(compile_and_save_uncompressed, parsepaths, max(1, round(file_count/1000)))
			for i in range(file_count):
				try:
					path, err = next(compiled_files_it)
				except StopIteration:
					log(f"\n[!] Pool returned fewer results than expected (получено {i} из {file_count})")
					break
				except Exception as e:
					log(f"\n[!] Pool error while fetching result #{i}: {e}")
					log(traceback.format_exc())
					break

				if err:
					failed.append((path, err))
					log(f"\n[!] FAILED: {path}")
					log(err)

				progress = 100*(i+1)/file_count
				sys.stdout.write('\x1b[2k')
				print(f'\r{progress:.1f}% done', end='', flush=True)
	else:
		for i, f in enumerate(parsepaths):
			log(f"[{i+1}/{file_count}] compiling: {f}")
			try:
				compile_file(f, compress)
			except Exception:
				failed.append((f, traceback.format_exc()))
				log(f"[!] FAILED: {f}")
				log(traceback.format_exc())
			progress = 100*(i+1)/file_count
			sys.stdout.write('\x1b[2k')
			print(f'\r{progress:.1f}% done', end='', flush=True)

	print()

	log("\nLinking static files...")
	for path in linkpaths:
		if path.startswith( script_build_path ):
			destpath = os.path.relpath( path, script_build_path )
		else:
			destpath = os.path.relpath( path, 'src' )
		destpath = os.path.join( 'build', destpath )
		link_file( path, destpath )

	end = time.time()

	if failed:
		log(f"\n=== !!! BUILD FINISHED WITH {len(failed)} FAILED FILES !!! ===")
		for path, err in failed:
			log(f"  FAILED: {path}")
			log(err)
			log('-' * 60)
	else:
		log("\n=== Build finished, no failures ===")

	log(f"Elapsed: {end - start:.2f}s")


if __name__ == '__main__':
	try:
		compile()
	except KeyboardInterrupt:
		log('\n[!] Прервано пользователем (Ctrl+C).')
	except SystemExit:
		raise
	except BaseException:
		log('\n=== !!! BUILD CRASHED WITH UNHANDLED EXCEPTION !!! ===')
		log(traceback.format_exc())
	finally:
		input('\nНажми Enter, чтобы закрыть окно...')
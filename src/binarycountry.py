import os
import sys
import glob
import traceback
from collections import Counter

def parse_line(line):
	s = line.strip()
	ss = s.split('"')
	tokens = []
	for i,sss in enumerate(ss):
		if i%2==0:
			sss = sss.replace("="," = ").replace("{"," { ").replace("}"," } ")
			if "#" in sss:
				sss = sss.split("#")[0]
				tokens.extend(sss.split())
				return tokens
			tokens.extend(sss.split())
		else:
			tokens.append('"%s"' % sss)
	return tokens

def parse_file(fn):
	def update(dic, new):
		if isinstance(new, dict):
			new = new.items()
		for key, val in new:
			if key not in dic:
				dic[key] = val
			elif isinstance(dic[key], list):
				dic[key].append(val)
			else:
				dic[key] = [dic[key], val]
	d = {}
	names = []
	stack = [(d,"")]
	tokens = []
	key = ""
	with open(fn,"rb") as f:
		ff = f.read()
		fff = ff.decode("iso-8859-1")
		for line in fff.splitlines():
			tokens += parse_line(line)
		for token in tokens:
			if token == "=":
				key = names.pop()
			elif token == "{":
				dd = {}
				update(stack[-1][0], {key: dd})
				stack.append((dd,key))
				key = ""
			elif token == "}":
				if len(stack[-1][0]):
					update(stack.pop()[0], [(n,n) for n in names])
				else:
					k = stack.pop()[1]
					stack[-1][0][k] = []
					update(stack[-1][0], [(k,n) for n in names])
				names = []
			else:
				names.append(token)
				if key:
					update(stack[-1][0], {key: names.pop()})
					key = ""
	return d


def btree(lst, form, body, offset=0):
	if not len(lst):
		return ''
	elif len(lst) == 1:
		return body % lst[0]
	else:
		mid = len(lst) // 2
		return form % (offset + mid + 1,
					   btree(lst[mid:], form.replace('\n', '\n\t'), body, offset + mid),
					   btree(lst[:mid], form.replace('\n', '\n\t'), body, offset))


def main():
	script_dir = os.path.dirname(os.path.abspath(__file__))
	os.chdir(script_dir)
	print("Папка:", os.getcwd())

	pattern = os.path.join('common', 'country_tags', '*.txt')
	files = sorted(glob.glob(pattern))
	print("Файлов найдено:", len(files))
	for f in files:
		print("  ", f)

	if not files:
		print("!!! Нет файлов country_tags.")
		return

	tags = []
	for f in files:
		tmp = parse_file(f)
		keys = list(tmp.keys())
		print("%s -> %d тегов" % (f, len(keys)))
		tags.extend(keys)

	print()
	print("Всего тегов в списке:", len(tags))

	# Диагностика дублей (просто информация, ничего не удаляем)
	cnt = Counter(tags)
	dupes = {k: v for k, v in cnt.items() if v > 1}
	if dupes:
		print("Дубликаты (каждый получит свой ID по позиции):")
		for k, v in sorted(dupes.items()):
			print("   %s x%d" % (k, v))
	else:
		print("Дубликатов нет.")
	print()

	out_dir = os.path.join('common', 'scripted_effects')
	if not os.path.isdir(out_dir):
		os.makedirs(out_dir)

	# ---------- SYS-GetTag.txt ----------
	cond = 'check_key = { lhs = $var$ value = %s }'
	body = '%s = { save_event_target_as = $return$ }'
	form = 'if = { limit = { %s }\n\t%s\n}\nelse = {\n\t%s\n}' % (cond, '%s', '%s')

	tree = btree(tags, form, body)
	tree_indented = '\n'.join('\t' + line for line in tree.split('\n'))
	get_content = 'POP_GetTag = {\n' + tree_indented + '\n}\n'
	with open(os.path.join(out_dir, 'SYS-GetTag.txt'), 'w') as f:
		f.write(get_content)
	print("Записан SYS-GetTag.txt")

	# ---------- SYS-SetTagID.txt ----------
	# ID = позиция в списке, не по имени — так дубликаты получают разные ID
	lines = ''
	for i, tag in enumerate(tags):
		lines += '\t%s = { set_key = { lhs = ID_Tag value = %d } }\n' % (tag, i + 1)
	set_content = 'POP_SetIDTag = {\n' + lines + '}\n'
	with open(os.path.join(out_dir, 'SYS-SetTagID.txt'), 'w') as f:
		f.write(set_content)
	print("Записан SYS-SetTagID.txt")

	print()
	print("=== ГОТОВО ===")


if __name__ == "__main__":
	try:
		main()
	except Exception:
		print("=== ОШИБКА ===")
		traceback.print_exc()
	finally:
		try:
			input("\nEnter...")
		except EOFError:
			pass
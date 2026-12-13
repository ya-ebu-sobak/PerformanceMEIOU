import sys
import traceback

import apply_scripts

if __name__ == '__main__':
	try:
		apply_scripts.compile(compress=True, parse_init=False)
	except KeyboardInterrupt:
		print('\n[!] Прервано пользователем (Ctrl+C).', flush=True)
	except SystemExit:
		raise
	except BaseException:
		print('\n=== !!! BUILD CRASHED WITH UNHANDLED EXCEPTION !!! ===', flush=True)
		traceback.print_exc()
	finally:
		try:
			input('\nНажми Enter, чтобы закрыть окно...')
		except EOFError:
			pass
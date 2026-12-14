"""Locate the external SH4 toolchain independently of the project location."""
from pathlib import Path
import os
import shutil

def resolve_toolchain(explicit=None):
    configured=explicit or os.environ.get('SH4_TOOLCHAIN')
    if configured:
        directory=Path(configured).expanduser().resolve()
    else:
        compiler=shutil.which('sh-elf-gcc.exe') or shutil.which('sh-elf-gcc')
        directory=(Path(compiler).resolve().parent if compiler else
                   Path('sh-elf/bin'))
    required=['sh-elf-gcc.exe','sh-elf-gdb.exe','sh-elf-nm.exe','sh-elf-objcopy.exe','sh-elf-objdump.exe']
    missing=[name for name in required if not (directory/name).is_file()]
    if missing:
        raise FileNotFoundError('Incomplete SH4 toolchain at '+str(directory)+': '+', '.join(missing)+'. Set --toolchain or SH4_TOOLCHAIN.')
    return directory

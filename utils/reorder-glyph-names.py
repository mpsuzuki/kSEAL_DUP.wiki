#!/usr/bin/env python3

import re
import sys
import shutil
import argparse
from pathlib import Path

def parse_args():
  parser = argparse.ArgumentParser(
    description="reorder glyph names"
  )
  parser.add_argument("--backup-suffix", default="bak",
    help="suffix to backup the files to be modified. default: bak"
  )
  parser.add_argument("--backup-force", action="store_true",
    help="by default, if backup files are found, do not backup"
  ) 
  parser.add_argument("--verbose", "-v", action="count", default=0,
    help="verbose mode"
  )
  parser.add_argument("--dry-run", "-n", action="store_true",
    help="print the contents to be written in the output, but do not write"
  )
  parser.add_argument("files", nargs="*",
    help="files to be processed"
  )
  args = parser.parse_args()
  return args

def backup(args, path_source: Path):
  if not path_source.exists():
    return None

  path_backup = path_source.with_suffix(path_source.suffix + "." + args.backup_suffix)
  if path_backup.exists() and not args.backup_force:
    return path_backup

  shutil.copy2(path_source, path_backup)
  return path_backup

def main():
  args = parse_args()
  
  for str_file in args.files:
    path_file = Path(str_file)
    path_backup = backup(args, path_file) 
    if path_backup is None:
      continue

    lines_in = path_backup.read_text(encoding="utf-8").splitlines()
    lines_out = []

    for line in lines_in:
      if line.startswith("```U+") and line.endswith("```"):
        # print(line[3:-3].split("\t"))
        toks = re.split(r"\s+", line[3:-3])
        if (args.verbose > 0):
          print(toks)
        # [ucs, prop_key, prop_values] = line[3:-3].split("\t")
        ucs = toks[0]
        prop_key = toks[1]
        prop_values = toks[2:]
        prop_values_sorted = " ".join(sorted(prop_values))
        line = "\t".join([
          "```" + ucs,
          prop_key,
          prop_values_sorted + "```",
        ])
      lines_out.append(line)

    modified_content = "\n".join(lines_out) + "\n"
    if args.dry_run:
      print(f"### the contents in below would be written to {str(path_file)}")
      print(modified_content)
    else:
      print(f"### write {str(path_file)}", file=sys.stderr)
      path_file.write_text(modified_content)

if __name__ == "__main__":
  main()

#!/usr/bin/env python3
"""
Code Quality Check Tool

This tool runs all configured code quality rules to check code.
"""
import argparse
import os
import sys
from pathlib import Path

from rules.cq_rules.rule_001 import Rule001


def main():
    """Main function"""
    try:
        parser = argparse.ArgumentParser(
            prog='error-format-check',
            description=(
                'Error Format Tracing Tool\n'
                'Check whether the `error` argument passed to `CheckDeletedDiag` method '
                'in Terraform Provider code has been formatted. Formatting errors corrupts '
                'the original error type, preventing effective error recognition.'
            ),
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog=(
                'Examples:\n'
                '  error-format-check -d /path/to/terraform-provider-huaweicloud\n'
                '  error-format-check -d ./huaweicloud/services/fgs\n'
                '  error-format-check -d /path/to/file.go\n'
                '  error-format-check -d /path/to/dir -p true\n'
                '\n'
                'For more information, visit:\n'
                '  https://github.com/Lance52259/errors-format-tracing'
            )
        )
        
        parser.add_argument(
            '-d', '--directory',
            dest='target_path',
            required=True,
            metavar='<directory_or_file>',
            help='Target directory or Go file to check'
        )
        
        parser.add_argument(
            '-p', '--process',
            dest='show_progress',
            type=str,
            choices=['true', 'false'],
            default='false',
            metavar='<true|false>',
            help='Whether to show progress information (default: false)'
        )
        
        # Parse arguments
        args = parser.parse_args()
        
        target_path = args.target_path
        
        if not os.path.exists(target_path):
            print(f"Error: {target_path} does not exist", file=sys.stderr)
            sys.exit(1)
        
        # If it's a file, use its parent directory
        if os.path.isfile(target_path):
            root_dir = os.path.dirname(target_path)
        else:
            root_dir = target_path
        
        root_path = Path(root_dir)
        
        # Parse process option
        show_progress = args.show_progress.lower() == 'true'
        
        # Register all rules
        rules = [
            Rule001(show_progress=show_progress),
        ]
        
        all_issues = []
        
        # Run all rules
        for rule in rules:
            if show_progress:
                print(f"\nRunning {rule.rule_id}: {rule.rule_name}...", flush=True)
            sys.stdout.flush()
            issues = rule.check(root_path)
            all_issues.extend(issues)
            if show_progress:
                print(f"  Found {len(issues)} issue(s)", flush=True)
            sys.stdout.flush()
        
        # Output results
        if all_issues:
            print("\n" + "=" * 80)
            print("ERROR - Issues found:")
            print("=" * 80)
            
            for issue in all_issues:
                print(f"Error - {issue.file_path} (line {issue.line_number}): {issue.message}")
            
            print(f"\nTotal: {len(all_issues)} issue(s) found")
            sys.exit(len(all_issues))
        else:
            if show_progress:
                print("\n✓ No issues found!")
            sys.exit(0)
    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"Error: Unexpected error occurred: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

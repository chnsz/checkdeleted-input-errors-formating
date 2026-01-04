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


def print_usage():
    """Print usage information"""
    print("Error Format Tracing Tool")
    print("=" * 60)
    print("\nUsage:")
    print("  error-format-check <directory_or_file>")
    print("  error-format-check [OPTIONS]")
    print("\nOptions:")
    print("  -h, --help     Show this help message and exit")
    print("\nArguments:")
    print("  <directory_or_file>    Target directory or Go file to check")
    print("\nExamples:")
    print("  error-format-check /path/to/terraform-provider-huaweicloud")
    print("  error-format-check ./huaweicloud/services/fgs")
    print("  error-format-check /path/to/file.go")
    print("\nDescription:")
    print("  This tool checks whether the `error` argument passed to `CheckDeletedDiag`")
    print("  method in Terraform Provider code has been formatted. Formatting errors")
    print("  corrupts the original error type, preventing effective error recognition.")
    print("\nFor more information, visit:")
    print("  https://github.com/Lance52259/errors-format-tracing")


def main():
    """Main function"""
    # Check for help flag
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print_usage()
        sys.exit(0)
    
    if len(sys.argv) < 2:
        print("Error: No target directory or file specified", file=sys.stderr)
        print("\nUse 'error-format-check --help' for usage information.", file=sys.stderr)
        sys.exit(1)
    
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
    
    # Register all rules
    rules = [
        Rule001(),
    ]
    
    all_issues = []
    
    # Run all rules
    for rule in rules:
        print(f"\nRunning {rule.rule_id}: {rule.rule_name}...", flush=True)
        sys.stdout.flush()
        issues = rule.check(root_path)
        all_issues.extend(issues)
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
        print("\n✓ No issues found!")
        sys.exit(0)


if __name__ == "__main__":
    main()

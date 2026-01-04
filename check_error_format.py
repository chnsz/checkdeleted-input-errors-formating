#!/usr/bin/env python3
"""
Code Quality Check Tool

This tool runs all configured code quality rules to check code.
"""
import os
import sys
from pathlib import Path

from rules.cq_rules.rule_001 import Rule001


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python3 check_error_format.py <root_directory_or_file>")
        print("Example: python3 check_error_format.py /path/to/terraform-provider-huaweicloud")
        print("Example: python3 check_error_format.py /path/to/file.go")
        sys.exit(1)
    
    target_path = sys.argv[1]
    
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
        print(f"\nRunning {rule.rule_id}: {rule.rule_name}...")
        issues = rule.check(root_path)
        all_issues.extend(issues)
        print(f"  Found {len(issues)} issue(s)")
    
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

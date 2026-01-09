# GitHub Actions Workflow Integration Guide

This document explains how to integrate the Error Format Tracing Tool into GitHub Actions workflows in other repositories.

## Table of Contents

- [Quick Start](#quick-start)
- [Method 1: Using Workflow Template (Recommended)](#method-1-using-workflow-template-recommended)
- [Method 2: Using Action Approach](#method-2-using-action-approach)
- [Method 3: Direct Repository Clone](#method-3-direct-repository-clone)
- [Configuration Options](#configuration-options)
- [Troubleshooting](#troubleshooting)

## Quick Start

### Method 1: Using Workflow Template (Recommended)

1. **Copy Template File**

   Copy `.github/workflows/check-error-format-external.yml.example` to the target repository:

   ```bash
   # In the target repository
   mkdir -p .github/workflows
   cp /path/to/checkdeleted-input-errors-formating/.github/workflows/check-error-format-external.yml.example \
      .github/workflows/check-error-format.yml
   ```

   Or download directly from GitHub:

   ```bash
   curl -o .github/workflows/check-error-format.yml \
     https://raw.githubusercontent.com/chnsz/checkdeleted-input-errors-formating/v1.0.0/.github/workflows/check-error-format-external.yml.example
   ```

2. **Adjust Configuration**

   Modify trigger conditions and path filters as needed:

   ```yaml
   on:
     pull_request:
       paths:
         - '**.go'
     push:
       branches:
         - main
         - master
   ```

3. **Commit and Push**

   ```bash
   git add .github/workflows/check-error-format.yml
   git commit -m "Add error format checking workflow"
   git push
   ```

### Method 2: Using Action Approach

If the tool is published as a GitHub Action, you can use the following approach:

```yaml
name: Check Error Format

on:
  pull_request:
    paths:
      - '**.go'
  push:
    branches:
      - main

jobs:
  check-error-format:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Run Error Format Check
        uses: chnsz/checkdeleted-input-errors-formating@v1.0.0
        with:
          directory: '.'
          show-progress: 'false'
```

**Note**: The current version has not been published as a GitHub Action yet. This method requires creating an `action.yml` file first.

### Method 3: Direct Repository Clone

The simplest way is to directly clone the tool repository and use it in the workflow:

```yaml
name: Check Error Format

on:
  pull_request:
    paths:
      - '**.go'
  push:
    branches:
      - main

jobs:
  check-error-format:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'

      - name: Set up Go
        uses: actions/setup-go@v5
        with:
          go-version: '1.19'

      - name: Checkout Error Format Tracing Tool
        uses: actions/checkout@v4
        with:
          repository: chnsz/checkdeleted-input-errors-formating
          ref: v1.0.0  # Use specific version, or use main for latest version
          path: error-format-tool

      - name: Build Go AST parser
        run: |
          cd error-format-tool/rules/cq_rules
          go build -o go_ast_parser go_ast_parser.go

      - name: Run error format checker
        run: |
          cd error-format-tool
          python3 check_error_format.py -d ${{ github.workspace }} -p false
```

## Configuration Options

### Version Selection

Specify the tool version in the workflow:

```yaml
- name: Checkout Error Format Tracing Tool
  uses: actions/checkout@v4
  with:
    repository: chnsz/checkdeleted-input-errors-formating
    ref: v1.0.0  # Use specific version (recommended)
    # ref: main   # Use main branch (get latest features)
    path: error-format-tool
```

**Recommendations**:
- **Production**: Use specific version tags (e.g., `v1.0.0`)
- **Development/Testing**: Use main branch (`main`) to get latest features

### Trigger Conditions

Configure trigger conditions according to project needs:

```yaml
on:
  # Trigger on Pull Request
  pull_request:
    paths:
      - '**.go'
  
  # Trigger on push to specific branches
  push:
    branches:
      - main
      - master
  
  # Manual trigger
  workflow_dispatch:
  
  # Scheduled trigger (optional)
  schedule:
    - cron: '0 0 * * 0'  # Run every Sunday at midnight
```

### Path Filtering

Check only specific directories:

```yaml
on:
  pull_request:
    paths:
      - 'huaweicloud/services/**/*.go'
      - 'huaweicloud/data/**/*.go'
```

### Target Directory

Modify the target directory to check:

```yaml
- name: Run error format checker
  run: |
    cd error-format-tool
    # Check entire repository
    python3 check_error_format.py -d ${{ github.workspace }}
    
    # Or check specific directory
    python3 check_error_format.py -d ${{ github.workspace }}/huaweicloud/services
    
    # Or check specific file
    python3 check_error_format.py -d ${{ github.workspace }}/path/to/file.go
```

### Show Progress Information

Enable progress output (for debugging):

```yaml
- name: Run error format checker
  run: |
    cd error-format-tool
    python3 check_error_format.py -d ${{ github.workspace }} -p true
```

### Failure Strategy

By default, the workflow will not fail even if issues are found (only displays results). If you need the workflow to fail when issues are found:

```yaml
- name: Run error format checker
  run: |
    set +e
    output=$(cd error-format-tool && python3 check_error_format.py -d ${{ github.workspace }} 2>&1)
    exit_code=$?
    set -e
    
    echo "$output"
    
    # If issues found (exit_code > 2), fail workflow
    if [ $exit_code -gt 2 ]; then
      echo "❌ Found $exit_code issue(s)"
      exit 1
    fi
    
    echo "✅ No issues found"
    exit 0
```

## Complete Examples

### Example 1: Basic Configuration

```yaml
name: Check Error Format

on:
  pull_request:
    paths:
      - '**.go'
  push:
    branches:
      - main

jobs:
  check-error-format:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'

      - name: Set up Go
        uses: actions/setup-go@v5
        with:
          go-version: '1.19'

      - name: Checkout Error Format Tracing Tool
        uses: actions/checkout@v4
        with:
          repository: chnsz/checkdeleted-input-errors-formating
          ref: v1.0.0
          path: error-format-tool

      - name: Build Go AST parser
        run: |
          cd error-format-tool/rules/cq_rules
          go build -o go_ast_parser go_ast_parser.go

      - name: Run error format checker
        run: |
          cd error-format-tool
          python3 check_error_format.py -d ${{ github.workspace }}
```

### Example 2: Check Specific Directory Only

```yaml
name: Check Error Format

on:
  pull_request:
    paths:
      - 'services/**/*.go'

jobs:
  check-error-format:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'

      - name: Set up Go
        uses: actions/setup-go@v5
        with:
          go-version: '1.19'

      - name: Checkout Error Format Tracing Tool
        uses: actions/checkout@v4
        with:
          repository: chnsz/checkdeleted-input-errors-formating
          ref: v1.0.0
          path: error-format-tool

      - name: Build Go AST parser
        run: |
          cd error-format-tool/rules/cq_rules
          go build -o go_ast_parser go_ast_parser.go

      - name: Run error format checker
        run: |
          cd error-format-tool
          # Check only services directory
          python3 check_error_format.py -d ${{ github.workspace }}/services
```

### Example 3: Fail on Issues Found

```yaml
name: Check Error Format

on:
  pull_request:
    paths:
      - '**.go'

jobs:
  check-error-format:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'

      - name: Set up Go
        uses: actions/setup-go@v5
        with:
          go-version: '1.19'

      - name: Checkout Error Format Tracing Tool
        uses: actions/checkout@v4
        with:
          repository: chnsz/checkdeleted-input-errors-formating
          ref: v1.0.0
          path: error-format-tool

      - name: Build Go AST parser
        run: |
          cd error-format-tool/rules/cq_rules
          go build -o go_ast_parser go_ast_parser.go

      - name: Run error format checker
        run: |
          set +e
          output=$(cd error-format-tool && python3 check_error_format.py -d ${{ github.workspace }} 2>&1)
          exit_code=$?
          set -e
          
          echo "$output"
          
          # Check for tool execution errors
          if echo "$output" | grep -qE "(SyntaxError|IndentationError|ImportError|ModuleNotFoundError|Traceback)"; then
            echo "❌ Tool execution failed"
            exit 1
          fi
          
          # If issues found, fail workflow
          if [ $exit_code -gt 2 ]; then
            echo "❌ Found $exit_code issue(s)"
            exit 1
          fi
          
          echo "✅ No issues found"
```

## Troubleshooting

### Issue 1: Go AST Parser Not Found

**Symptoms**: Tool falls back to regex-based mode

**Solution**: Ensure Go is properly set up and the build step succeeds:

```yaml
- name: Set up Go
  uses: actions/setup-go@v5
  with:
    go-version: '1.19'

- name: Build Go AST parser
  run: |
    cd error-format-tool/rules/cq_rules
    go build -o go_ast_parser go_ast_parser.go
    ls -la go_ast_parser  # Verify file exists
```

### Issue 2: Python Version Incompatibility

**Symptoms**: Syntax errors or import errors

**Solution**: Use Python 3.10 or higher:

```yaml
- name: Set up Python
  uses: actions/setup-python@v5
  with:
    python-version: '3.10'
```

### Issue 3: Path Problems

**Symptoms**: Cannot find files to check

**Solution**: Ensure relative paths are correct. If the tool is in the `error-format-tool` directory, the directory to check is in the parent directory:

```yaml
- name: Run error format checker
  run: |
    cd error-format-tool
    # Use absolute path (recommended)
    python3 check_error_format.py -d ${{ github.workspace }}
    
    # Or use relative path
    python3 check_error_format.py -d ..
```

### Issue 4: Permission Problems

**Symptoms**: Cannot clone tool repository

**Solution**: Ensure correct token is used:

```yaml
- name: Checkout Error Format Tracing Tool
  uses: actions/checkout@v4
  with:
    repository: chnsz/checkdeleted-input-errors-formating
    ref: v1.0.0
    path: error-format-tool
    token: ${{ secrets.GITHUB_TOKEN }}  # Can be omitted for public repositories
```

## Best Practices

1. **Use Version Tags**: Use specific version tags (e.g., `v1.0.0`) in production environments, not the main branch
2. **Path Filtering**: Use path filtering to reduce unnecessary workflow runs
3. **Error Handling**: Decide whether to fail the workflow when issues are found based on project requirements
4. **Regular Updates**: Regularly update tool versions to get latest features and fixes
5. **Testing**: Test workflows in Pull Requests before merging to main branch

## Related Resources

- [Project Homepage](https://github.com/chnsz/checkdeleted-input-errors-formating)
- [README.md](../../README.md)
- [CHANGELOG.md](../../CHANGELOG.md)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Chinese Version](../zh-cn/WORKFLOW_INTEGRATION.md)


# Error Format Tracing Tool

A tool for checking whether the `error` argument used by the `CheckDeletedDiag` method in Terraform Provider code is formatted.

## Project Structure

```
errors-format-tracing/
├── check_error_format.py     # Main check script
├── requirements.txt          # Dependencies file
├── README.md                 # Documentation
├── LICENSE                   # License
├── tools/                    # Tool scripts directory
│   ├── en-us/                # English tool scripts
│   │   └── quick_install.sh  # Quick install script (English)
│   └── zh-cn/                # Chinese tool scripts
│       └── quick_install.sh  # Quick install script (Chinese)
└── rules/                    # Rules directory
    ├── __init__.py
    ├── base_rule.py          # Base rule class
    └── cq_rules/             # Code quality rules
        ├── __init__.py
        └── rule_001.py       # CQ.001 rule
```

## Rule System

The project adopts a rule-based architecture, where each code quality rule is an independent class:

- **Base Rule Class** (`rules/base_rule.py`): Defines the interface that all rules must implement
- **CQ.001 Rule** (`rules/cq_rules/rule_001.py`): Checks whether the error parameter of the CheckDeletedDiag method is formatted

### Current Rules

#### CQ.001: Prohibiting Formatting of the `error` Argument of the `CheckDeletedDiag` Method

This rule checks whether the `error` parameter used by the `common.CheckDeletedDiag` method in Terraform Provider code is formatted. If the `error` parameter is formatted (e.g., using `fmt.Errorf`), it will corrupt the original error type, causing the method to fail to effectively recognize the error content.

## Problem Description

In Terraform Provider code, the `common.CheckDeletedDiag` method is used to check whether a resource has been deleted. If the `error` parameter passed in is formatted (e.g., using `fmt.Errorf`), it will corrupt the original error type, causing the method to fail to effectively recognize the error content.

## Features

The tool will:
1. Scan all `.go` files in the specified directory
2. Find all calls to `common.CheckDeletedDiag`
3. Trace the source function of the second parameter (error)
4. Check whether the function formats the error (e.g., `fmt.Errorf`)
5. Output discovered issues

## Usage

### Quick Installation (Recommended)

Use the one-click installation script to quickly deploy the tool locally:

**English Version:**
```bash
curl -fsSL https://raw.githubusercontent.com/Lance52259/errors-format-tracing/master/tools/en-us/quick_install.sh | bash
```

**Chinese Version:**
```bash
curl -fsSL https://raw.githubusercontent.com/Lance52259/errors-format-tracing/master/tools/zh-cn/quick_install.sh | bash
```

After installation, the tool will be installed to `~/.local/bin/error-format-check` and the PATH environment variable will be automatically configured.

After installation, you can use it directly:

```bash
error-format-check -d <directory_or_file>
```

Examples:
```bash
error-format-check -d /path/to/terraform-provider-huaweicloud
error-format-check -d ./huaweicloud/services/fgs
error-format-check -d /path/to/file.go
error-format-check --help  # Show help information
```

**Note:** If the command is not available after installation, run `source ~/.bashrc` (or `source ~/.zshrc`) to refresh the environment variables, or reopen the terminal.

### Manual Installation

If you need to install manually, you can clone the repository and run it directly:

```bash
git clone https://github.com/Lance52259/errors-format-tracing.git
cd errors-format-tracing
python3 check_error_format.py -d <root_directory>
```

Example:
```bash
python3 check_error_format.py -d /path/to/terraform-provider-huaweicloud
python3 check_error_format.py -d ./huaweicloud/services/fgs
python3 check_error_format.py --help  # Show help information
```

### GitHub Actions

The tool can be run in GitHub Actions. See `.github/workflows/check-error-format.yml`.

## Output Format

When issues are found, the tool will output:

```
Error - <relative_file_path> (line <line_number>): Formatting the `error` argument of the `CheckDeleted` method is prohibited. It will corrupt the original error type, causing the method to fail to effectively recognize the error content.
```

## Detection Rules

The tool detects the following formatting patterns:
- `fmt.Errorf(...)` used in return statements
- `fmt.Sprintf(...)` + `errors.New(...)` combinations
- Other error formatting patterns

## Examples

### Problematic Code

```go
func GetDependencyVersionById(client *golangsdk.ServiceClient, resourceId string) (interface{}, error) {
    // ...
    requestResp, err := client.Request("GET", getPath, &getOpt)
    if err != nil {
        return nil, fmt.Errorf("error querying dependency package version (%s): %s", dependVersion, err)
    }
    return utils.FlattenResponse(requestResp)
}

func resourceDependencyVersionRead(_ context.Context, d *schema.ResourceData, meta interface{}) diag.Diagnostics {
    // ...
    respBody, err := GetDependencyVersionById(client, resourceId)
    if err != nil {
        return common.CheckDeletedDiag(d, err, "FunctionGraph dependency package version")
    }
    // ...
}
```

The above code will be detected as problematic because the `GetDependencyVersionById` function uses `fmt.Errorf` to format the error.

### Correct Code

```go
func GetDependencyVersionById(client *golangsdk.ServiceClient, resourceId string) (interface{}, error) {
    // ...
    requestResp, err := client.Request("GET", getPath, &getOpt)
    if err != nil {
        return nil, err  // Return the original error directly without formatting
    }
    return utils.FlattenResponse(requestResp)
}
```

## Adding New Rules

To add a new code quality rule:

1. Create a new rule file in the `rules/cq_rules/` directory (e.g., `rule_002.py`)
2. Inherit the `BaseRule` class and implement the `check()` method
3. Register the new rule in `check_error_format.py`

Example:

```python
from rules.base_rule import BaseRule, Issue
from pathlib import Path
from typing import List

class Rule002(BaseRule):
    def __init__(self):
        super().__init__(
            rule_id="CQ.002",
            rule_name="Rule Name",
            description="Rule Description"
        )
    
    def check(self, root_dir: Path) -> List[Issue]:
        # Implement check logic
        # Use self.add_issue() to add issues
        return self.get_issues()
```

## Dependencies

This tool only uses Python 3 standard library and requires no additional dependencies.

## License

See LICENSE file.

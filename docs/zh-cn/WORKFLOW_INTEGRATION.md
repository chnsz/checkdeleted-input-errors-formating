# GitHub Actions Workflow 集成指南

本文档说明如何在其他仓库的 GitHub Actions workflow 中集成 Error Format Tracing Tool。

## 目录

- [快速开始](#快速开始)
- [方法一：使用 Workflow 模板（推荐）](#方法一使用-workflow-模板推荐)
- [方法二：使用 Action 方式](#方法二使用-action-方式)
- [方法三：直接克隆仓库](#方法三直接克隆仓库)
- [配置选项](#配置选项)
- [故障排除](#故障排除)

## 快速开始

### 方法一：使用 Workflow 模板（推荐）

1. **复制模板文件**

   将 `.github/workflows/check-error-format-external.yml.example` 复制到目标仓库：

   ```bash
   # 在目标仓库中
   mkdir -p .github/workflows
   cp /path/to/checkdeleted-input-errors-formating/.github/workflows/check-error-format-external.yml.example \
      .github/workflows/check-error-format.yml
   ```

   或者直接从 GitHub 下载：

   ```bash
   curl -o .github/workflows/check-error-format.yml \
     https://raw.githubusercontent.com/chnsz/checkdeleted-input-errors-formating/v1.0.0/.github/workflows/check-error-format-external.yml.example
   ```

2. **调整配置**

   根据需要修改触发条件和路径过滤：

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

3. **提交并推送**

   ```bash
   git add .github/workflows/check-error-format.yml
   git commit -m "Add error format checking workflow"
   git push
   ```

### 方法二：使用 Action 方式

如果工具发布为 GitHub Action，可以使用以下方式：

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

**注意**：当前版本尚未发布为 GitHub Action，此方法需要先创建 `action.yml` 文件。

### 方法三：直接克隆仓库

最简单的方式是直接克隆工具仓库并在 workflow 中使用：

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
          ref: v1.0.0  # 使用特定版本，或使用 main 获取最新版本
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

## 配置选项

### 版本选择

在 workflow 中指定工具版本：

```yaml
- name: Checkout Error Format Tracing Tool
  uses: actions/checkout@v4
  with:
    repository: chnsz/checkdeleted-input-errors-formating
    ref: v1.0.0  # 使用特定版本（推荐）
    # ref: main   # 使用主分支（获取最新功能）
    path: error-format-tool
```

**推荐做法**：
- **生产环境**：使用特定版本标签（如 `v1.0.0`）
- **开发/测试**：使用主分支（`main`）获取最新功能

### 触发条件

根据项目需求配置触发条件：

```yaml
on:
  # 在 Pull Request 时触发
  pull_request:
    paths:
      - '**.go'
  
  # 在推送到特定分支时触发
  push:
    branches:
      - main
      - master
  
  # 手动触发
  workflow_dispatch:
  
  # 定时触发（可选）
  schedule:
    - cron: '0 0 * * 0'  # 每周日午夜运行
```

### 路径过滤

只检查特定目录：

```yaml
on:
  pull_request:
    paths:
      - 'huaweicloud/services/**/*.go'
      - 'huaweicloud/data/**/*.go'
```

### 检查目标目录

修改检查的目标目录：

```yaml
- name: Run error format checker
  run: |
    cd error-format-tool
    # 检查整个仓库
    python3 check_error_format.py -d ${{ github.workspace }}
    
    # 或检查特定目录
    python3 check_error_format.py -d ${{ github.workspace }}/huaweicloud/services
    
    # 或检查特定文件
    python3 check_error_format.py -d ${{ github.workspace }}/path/to/file.go
```

### 显示进度信息

启用进度输出（用于调试）：

```yaml
- name: Run error format checker
  run: |
    cd error-format-tool
    python3 check_error_format.py -d ${{ github.workspace }} -p true
```

### 失败策略

默认情况下，即使发现问题，workflow 也不会失败（仅显示结果）。如果需要发现问题时失败 workflow：

```yaml
- name: Run error format checker
  run: |
    set +e
    output=$(cd error-format-tool && python3 check_error_format.py -d ${{ github.workspace }} 2>&1)
    exit_code=$?
    set -e
    
    echo "$output"
    
    # 如果发现问题（exit_code > 2），失败 workflow
    if [ $exit_code -gt 2 ]; then
      echo "❌ Found $exit_code issue(s)"
      exit 1
    fi
    
    echo "✅ No issues found"
    exit 0
```

## 完整示例

### 示例 1：基础配置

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

### 示例 2：仅检查特定目录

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
          # 只检查 services 目录
          python3 check_error_format.py -d ${{ github.workspace }}/services
```

### 示例 3：发现问题时失败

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
          
          # 检查工具执行错误
          if echo "$output" | grep -qE "(SyntaxError|IndentationError|ImportError|ModuleNotFoundError|Traceback)"; then
            echo "❌ Tool execution failed"
            exit 1
          fi
          
          # 如果发现问题，失败 workflow
          if [ $exit_code -gt 2 ]; then
            echo "❌ Found $exit_code issue(s)"
            exit 1
          fi
          
          echo "✅ No issues found"
```

## 故障排除

### 问题 1：找不到 Go AST 解析器

**症状**：工具回退到正则表达式模式

**解决方案**：确保 Go 已正确设置，并且构建步骤成功：

```yaml
- name: Set up Go
  uses: actions/setup-go@v5
  with:
    go-version: '1.19'

- name: Build Go AST parser
  run: |
    cd error-format-tool/rules/cq_rules
    go build -o go_ast_parser go_ast_parser.go
    ls -la go_ast_parser  # 验证文件存在
```

### 问题 2：Python 版本不兼容

**症状**：语法错误或导入错误

**解决方案**：使用 Python 3.10 或更高版本：

```yaml
- name: Set up Python
  uses: actions/setup-python@v5
  with:
    python-version: '3.10'
```

### 问题 3：路径问题

**症状**：找不到要检查的文件

**解决方案**：确保相对路径正确。如果工具在 `error-format-tool` 目录中，要检查的目录在上级目录：

```yaml
- name: Run error format checker
  run: |
    cd error-format-tool
    # 使用绝对路径（推荐）
    python3 check_error_format.py -d ${{ github.workspace }}
    
    # 或使用相对路径
    python3 check_error_format.py -d ..
```

### 问题 4：权限问题

**症状**：无法克隆工具仓库

**解决方案**：确保使用正确的 token：

```yaml
- name: Checkout Error Format Tracing Tool
  uses: actions/checkout@v4
  with:
    repository: chnsz/checkdeleted-input-errors-formating
    ref: v1.0.0
    path: error-format-tool
    token: ${{ secrets.GITHUB_TOKEN }}  # 对于公开仓库，可以省略
```

## 最佳实践

1. **使用版本标签**：在生产环境中使用特定版本标签（如 `v1.0.0`），而不是主分支
2. **路径过滤**：使用路径过滤减少不必要的 workflow 运行
3. **错误处理**：根据项目需求决定是否在发现问题时失败 workflow
4. **定期更新**：定期更新工具版本以获取最新功能和修复
5. **测试**：在合并到主分支之前，在 Pull Request 中测试 workflow

## 相关资源

- [项目主页](https://github.com/chnsz/checkdeleted-input-errors-formating)
- [README.md](../../README.md)
- [CHANGELOG.md](../../CHANGELOG.md)
- [GitHub Actions 文档](https://docs.github.com/en/actions)
- [英文版本文档](../en-us/WORKFLOW_INTEGRATION.md)


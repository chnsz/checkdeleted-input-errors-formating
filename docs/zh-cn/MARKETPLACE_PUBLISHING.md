# 发布到 GitHub Actions Marketplace

本指南说明如何将 Error Format Tracing Tool 发布到 GitHub Actions Marketplace。

## 前置条件

1. **仓库要求**：
   - ✅ 公开的 GitHub 仓库
   - ✅ 仓库根目录有有效的 `action.yml` 文件（已创建）
   - ✅ 包含使用说明的 README.md
   - ✅ LICENSE 文件（Apache 2.0）

2. **Action 元数据**（已在 `action.yml` 中配置）：
   - ✅ `name`: "Error Format Tracing"
   - ✅ `description`: 功能描述
   - ✅ `author`: 作者信息
   - ✅ `branding`: Marketplace 图标和颜色

## 发布步骤

### 步骤 1：验证 action.yml

确保 `action.yml` 有效且完整：

```bash
# 检查 action.yml 是否存在且有效
cat action.yml

# 验证 YAML 语法（如果安装了 yamllint）
yamllint action.yml
```

### 步骤 2：确保版本标签存在

您提到 v1.0.0 和 v1 标签已存在。验证：

```bash
# 检查现有标签
git tag -l

# 验证标签已推送到远程
git ls-remote --tags origin
```

如果标签不存在，创建它们：

```bash
# 创建版本标签
git tag -a v1.0.0 -m "Release version 1.0.0 - Initial release"
git push origin v1.0.0

# 创建主版本标签（推荐用于 actions）
git tag -a v1 -m "Version 1.x" -f
git push origin v1 -f
```

### 步骤 3：创建或更新 GitHub Release

1. 访问您的仓库：`https://github.com/chnsz/checkdeleted-input-errors-formating`
2. 点击右侧边栏的 **"Releases"**
3. 如果 v1.0.0 release 不存在，点击 **"Create a new release"**
4. 如果 release 已存在，点击 **"Edit release"**

### 步骤 4：配置 Release 发布到 Marketplace

1. **选择标签**：从下拉菜单中选择 `v1.0.0`
2. **Release 标题**：`v1.0.0 - Initial Release`
3. **描述**：从 CHANGELOG.md 复制 release notes 或使用下面的模板
4. **重要**：勾选复选框 **"Publish this Action to the GitHub Marketplace"**

### 步骤 5：填写 Marketplace 信息

当您勾选 "Publish this Action to the GitHub Marketplace" 时，会看到额外字段：

1. **分类**：选择 **"Code quality"**（最适合此工具）
2. **主要分类**：Code quality
3. **验证 action 元数据**：
   - Name: Error Format Tracing
   - Description: Check whether the error argument passed to CheckDeletedDiag method in Terraform Provider code has been formatted
   - Icon: alert-circle（已在 action.yml 中设置）
   - Color: red（已在 action.yml 中设置）

### 步骤 6：发布 Release

1. 检查所有信息
2. 点击 **"Publish release"** 或 **"Update release"**

### 步骤 7：Marketplace 审核

发布后：
- GitHub 将审核您的 action（通常需要几小时到几天）
- 您会收到关于审核状态的电子邮件通知
- 一旦批准，您的 action 将出现在 GitHub Actions Marketplace 中

## Release Notes 模板

使用此模板作为 release 描述：

```markdown
## Error Format Tracing Tool v1.0.0

### 🚀 Initial Release

A comprehensive tool for checking whether the `error` argument passed to `CheckDeletedDiag` method in Terraform Provider code has been formatted.

### ✨ Key Features

- **Error Format Detection**: Identifies when error parameters are formatted using `fmt.Errorf` or similar patterns
- **Go AST Parser**: Accurate function extraction using Go's AST parser for robust code analysis
- **Error Flow Tracing**: Traces error variables from `CheckDeletedDiag` calls back to their source functions
- **Context-Aware**: Only checks `ReadContext` methods, ignoring other contexts
- **High Performance**: Processes 3,340+ files in ~13.6 seconds with parallel processing

### 📋 Rule: CQ.001

Checks whether the `error` parameter used by `common.CheckDeletedDiag` method is formatted.

### 💻 Usage

```yaml
- name: Check Error Format
  uses: chnsz/checkdeleted-input-errors-formating@v1.0.0
  with:
    directory: '.'
    show-progress: 'false'
```

### 📖 Documentation

- [README](https://github.com/chnsz/checkdeleted-input-errors-formating/blob/v1.0.0/README.md)
- [Workflow Integration Guide](https://github.com/chnsz/checkdeleted-input-errors-formating/blob/v1.0.0/docs/en-us/WORKFLOW_INTEGRATION.md)
```

## 发布后检查清单

发布后，验证：

- [ ] Release 页面显示正确
- [ ] Marketplace 复选框已勾选
- [ ] Action 元数据正确
- [ ] README 链接正常工作
- [ ] Action 可以在 workflow 中使用（使用示例 workflow 测试）

## 测试已发布的 Action

创建测试 workflow 以验证 action 是否正常工作：

```yaml
name: Test Published Action

on:
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Check Error Format
        uses: chnsz/checkdeleted-input-errors-formating@v1.0.0
        with:
          directory: '.'
          show-progress: 'true'
```

## 故障排除

### Action 未出现在 Marketplace

**可能的原因**：
1. Marketplace 审核仍在进行中（检查电子邮件通知）
2. 仓库不是公开的
3. `action.yml` 有语法错误
4. Release 未发布到 marketplace（未勾选复选框）

**解决方案**：
- 等待审核完成（可能需要最多 48 小时）
- 验证仓库是公开的
- 检查 `action.yml` 语法
- 编辑 release 并确保勾选 marketplace 复选框

### Marketplace 被拒绝

**常见原因**：
- 缺少或不完整的 README
- `action.yml` 语法无效
- 缺少 LICENSE 文件
- 内容或描述不当

**解决方案**：
- 查看 GitHub 的 [Action 指南](https://docs.github.com/en/actions/creating-actions/publishing-actions-in-github-marketplace)
- 修复拒绝邮件中提到的任何问题
- 重新提交审核

## 更新 Action

发布新版本时：

1. 创建新版本标签（例如 `v1.1.0`）
2. 使用该标签创建新 release
3. 勾选 "Publish this Action to the GitHub Marketplace"
4. 更新 release notes
5. 发布 release

Marketplace 将自动更新以显示最新版本。

## 相关资源

- [GitHub Actions Marketplace](https://github.com/marketplace?type=actions)
- [创建 Actions 文档](https://docs.github.com/en/actions/creating-actions)
- [发布 Actions 指南](https://docs.github.com/en/actions/creating-actions/publishing-actions-in-github-marketplace)
- [Action 元数据语法](https://docs.github.com/en/actions/creating-actions/metadata-syntax-for-github-actions)


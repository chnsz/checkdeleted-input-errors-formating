# Publishing to GitHub Actions Marketplace

This guide explains how to publish the Error Format Tracing Tool to GitHub Actions Marketplace.

## Prerequisites

1. **Repository Requirements**:
   - ✅ Public GitHub repository
   - ✅ Valid `action.yml` file in repository root (already created)
   - ✅ Proper README.md with usage instructions
   - ✅ LICENSE file (Apache 2.0)

2. **Action Metadata** (already configured in `action.yml`):
   - ✅ `name`: "Error Format Tracing"
   - ✅ `description`: Clear description of functionality
   - ✅ `author`: Author information
   - ✅ `branding`: Icon and color for marketplace

## Step-by-Step Publishing Process

### Step 1: Verify action.yml

Ensure `action.yml` is valid and complete:

```bash
# Check if action.yml exists and is valid
cat action.yml

# Verify YAML syntax (if you have yamllint installed)
yamllint action.yml
```

### Step 2: Ensure Version Tags Exist

You mentioned that v1.0.0 and v1 tags already exist. Verify:

```bash
# Check existing tags
git tag -l

# Verify tags are pushed to remote
git ls-remote --tags origin
```

If tags don't exist, create them:

```bash
# Create version tag
git tag -a v1.0.0 -m "Release version 1.0.0 - Initial release"
git push origin v1.0.0

# Create major version tag (recommended for actions)
git tag -a v1 -m "Version 1.x" -f
git push origin v1 -f
```

### Step 3: Create or Update GitHub Release

1. Go to your repository on GitHub: `https://github.com/chnsz/checkdeleted-input-errors-formating`
2. Click **"Releases"** in the right sidebar
3. If v1.0.0 release doesn't exist, click **"Create a new release"**
4. If release exists, click **"Edit release"**

### Step 4: Configure Release for Marketplace

1. **Choose the tag**: Select `v1.0.0` from the dropdown
2. **Release title**: `v1.0.0 - Initial Release`
3. **Description**: Copy the release notes from CHANGELOG.md or use the template below
4. **Important**: Check the checkbox **"Publish this Action to the GitHub Marketplace"**

### Step 5: Fill Marketplace Information

When you check "Publish this Action to the GitHub Marketplace", you'll see additional fields:

1. **Category**: Select **"Code quality"** (most appropriate for this tool)
2. **Primary Category**: Code quality
3. **Verify action metadata**:
   - Name: Error Format Tracing
   - Description: Check whether the error argument passed to CheckDeletedDiag method in Terraform Provider code has been formatted
   - Icon: alert-circle (already set in action.yml)
   - Color: red (already set in action.yml)

### Step 6: Publish Release

1. Review all information
2. Click **"Publish release"** or **"Update release"**

### Step 7: Marketplace Review

After publishing:
- GitHub will review your action (usually takes a few hours to a few days)
- You'll receive an email notification about the review status
- Once approved, your action will appear in the GitHub Actions Marketplace

## Release Notes Template

Use this template for the release description:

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

## Post-Publishing Checklist

After publishing, verify:

- [ ] Release page displays correctly
- [ ] Marketplace checkbox is checked
- [ ] Action metadata is correct
- [ ] README links work correctly
- [ ] Action can be used in workflows (test with a sample workflow)

## Testing the Published Action

Create a test workflow to verify the action works:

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

## Troubleshooting

### Action Not Appearing in Marketplace

**Possible reasons**:
1. Marketplace review is still pending (check email notifications)
2. Repository is not public
3. `action.yml` has syntax errors
4. Release was not published to marketplace (checkbox not checked)

**Solutions**:
- Wait for review completion (can take up to 48 hours)
- Verify repository is public
- Check `action.yml` syntax
- Edit release and ensure marketplace checkbox is checked

### Marketplace Rejection

**Common reasons**:
- Missing or incomplete README
- Invalid `action.yml` syntax
- Missing LICENSE file
- Inappropriate content or description

**Solutions**:
- Review GitHub's [Action guidelines](https://docs.github.com/en/actions/creating-actions/publishing-actions-in-github-marketplace)
- Fix any issues mentioned in rejection email
- Resubmit for review

## Updating the Action

When releasing new versions:

1. Create new version tag (e.g., `v1.1.0`)
2. Create new release with the tag
3. Check "Publish this Action to the GitHub Marketplace"
4. Update release notes
5. Publish release

The marketplace will automatically update to show the latest version.

## Related Resources

- [GitHub Actions Marketplace](https://github.com/marketplace?type=actions)
- [Creating Actions Documentation](https://docs.github.com/en/actions/creating-actions)
- [Publishing Actions Guide](https://docs.github.com/en/actions/creating-actions/publishing-actions-in-github-marketplace)
- [Action Metadata Syntax](https://docs.github.com/en/actions/creating-actions/metadata-syntax-for-github-actions)


package main

import (
	"encoding/json"
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"path/filepath"
)

type FunctionInfo struct {
	Name          string `json:"name"`
	File          string `json:"file"`
	Line          int    `json:"line"`
	BodyStartLine int    `json:"body_start_line"`
	BodyEndLine   int    `json:"body_end_line"`
}

func extractFunctions(filePath string) ([]FunctionInfo, error) {
	fset := token.NewFileSet()
	node, err := parser.ParseFile(fset, filePath, nil, parser.ParseComments)
	if err != nil {
		return nil, err
	}

	var functions []FunctionInfo
	file := fset.File(node.Pos())

	ast.Inspect(node, func(n ast.Node) bool {
		switch fn := n.(type) {
		case *ast.FuncDecl:
			if fn.Name == nil {
				return true
			}

			funcName := fn.Name.Name
			funcLine := file.Position(fn.Pos()).Line

			// Get function body
			var bodyStartLine, bodyEndLine int
			if fn.Body != nil {
				bodyStartLine = file.Position(fn.Body.Pos()).Line
				bodyEndLine = file.Position(fn.Body.End()).Line
			} else {
				// Function declaration without body (interface method)
				bodyStartLine = funcLine
				bodyEndLine = funcLine
			}

			functions = append(functions, FunctionInfo{
				Name:          funcName,
				File:          filePath,
				Line:          funcLine,
				BodyStartLine: bodyStartLine,
				BodyEndLine:   bodyEndLine,
			})
		}
		return true
	})

	return functions, nil
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintf(os.Stderr, "Usage: %s <go_file_path>\n", os.Args[0])
		os.Exit(1)
	}

	filePath := os.Args[1]

	// Convert to absolute path
	absPath, err := filepath.Abs(filePath)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error: %v\n", err)
		os.Exit(1)
	}

	functions, err := extractFunctions(absPath)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error parsing file: %v\n", err)
		os.Exit(1)
	}

	// Output as JSON
	jsonData, err := json.Marshal(functions)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error marshaling JSON: %v\n", err)
		os.Exit(1)
	}

	fmt.Println(string(jsonData))
}

"""
Validation script for VLA (Vision-Language-Action) code examples.
This script validates the syntax and structure of code examples created for the VLA module.
"""
import ast
import os
import sys
from pathlib import Path

def validate_python_syntax(file_path):
    """Validate Python syntax in a file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Parse the content to check for syntax errors
        ast.parse(content)
        print(f"[OK] {file_path}: Syntax is valid")
        return True
    except SyntaxError as e:
        print(f"[ERROR] {file_path}: Syntax error - {e}")
        return False
    except Exception as e:
        print(f"[ERROR] {file_path}: Error - {e}")
        return False

def validate_whisper_examples():
    """Validate Whisper integration examples."""
    print("\nValidating Whisper integration examples...")

    # Check that the whisper examples file exists
    whisper_examples_path = Path("../website/docs/module-4-vla/whisper-examples.md")
    if not whisper_examples_path.exists():
        print(f"[ERROR] File does not exist: {whisper_examples_path}")
        return False

    print(f"[OK] Found Whisper examples file: {whisper_examples_path}")

    # Extract Python code blocks from the markdown file
    with open(whisper_examples_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split content into code blocks
    code_blocks = content.split('```python')
    code_blocks = code_blocks[1:]  # Remove first part (before first code block)

    valid_count = 0
    total_count = 0

    for i, block in enumerate(code_blocks):
        # Extract code until the closing ```
        code = block.split('```')[0].strip()
        if code:
            total_count += 1
            # Create a temporary file to validate the syntax
            temp_file = f"temp_whisper_{i}.py"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(code)

            if validate_python_syntax(temp_file):
                valid_count += 1

            # Remove the temporary file
            os.remove(temp_file)

    print(f"Whisper examples: {valid_count}/{total_count} code blocks have valid syntax")
    return valid_count == total_count

def validate_llm_planning_examples():
    """Validate LLM planning examples."""
    print("\nValidating LLM planning examples...")

    # Check that the llm planning examples file exists
    llm_examples_path = Path("../website/docs/module-4-vla/llm-planning-examples.md")
    if not llm_examples_path.exists():
        print(f"[ERROR] File does not exist: {llm_examples_path}")
        return False

    print(f"[OK] Found LLM planning examples file: {llm_examples_path}")

    # Extract Python code blocks from the markdown file
    with open(llm_examples_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split content into code blocks
    code_blocks = content.split('```python')
    code_blocks = code_blocks[1:]  # Remove first part (before first code block)

    valid_count = 0
    total_count = 0

    for i, block in enumerate(code_blocks):
        # Extract code until the closing ```
        code = block.split('```')[0].strip()
        if code:
            total_count += 1
            # Create a temporary file to validate the syntax
            temp_file = f"temp_llm_{i}.py"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(code)

            if validate_python_syntax(temp_file):
                valid_count += 1

            # Remove the temporary file
            os.remove(temp_file)

    print(f"LLM planning examples: {valid_count}/{total_count} code blocks have valid syntax")
    return valid_count == total_count

def validate_action_execution_examples():
    """Validate action execution examples."""
    print("\nValidating action execution examples...")

    # Check that the action execution examples file exists
    action_examples_path = Path("../website/docs/module-4-vla/action-execution-examples.md")
    if not action_examples_path.exists():
        print(f"[ERROR] File does not exist: {action_examples_path}")
        return False

    print(f"[OK] Found action execution examples file: {action_examples_path}")

    # Extract Python code blocks from the markdown file
    with open(action_examples_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split content into code blocks
    code_blocks = content.split('```python')
    code_blocks = code_blocks[1:]  # Remove first part (before first code block)

    valid_count = 0
    total_count = 0

    for i, block in enumerate(code_blocks):
        # Extract code until the closing ```
        code = block.split('```')[0].strip()
        if code:
            total_count += 1
            # Create a temporary file to validate the syntax
            temp_file = f"temp_action_{i}.py"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(code)

            if validate_python_syntax(temp_file):
                valid_count += 1

            # Remove the temporary file
            os.remove(temp_file)

    print(f"Action execution examples: {valid_count}/{total_count} code blocks have valid syntax")
    return valid_count == total_count

def validate_vla_architecture():
    """Validate VLA architecture examples."""
    print("\nValidating VLA architecture examples...")

    # Check that the VLA architecture file exists
    vla_arch_path = Path("../website/docs/module-4-vla/vla-architecture.md")
    if not vla_arch_path.exists():
        print(f"[ERROR] File does not exist: {vla_arch_path}")
        return False

    print(f"[OK] Found VLA architecture file: {vla_arch_path}")
    return True

def validate_whisper_integration():
    """Validate Whisper integration examples."""
    print("\nValidating Whisper integration examples...")

    # Check that the Whisper integration file exists
    whisper_int_path = Path("../website/docs/module-4-vla/whisper-integration.md")
    if not whisper_int_path.exists():
        print(f"[ERROR] File does not exist: {whisper_int_path}")
        return False

    print(f"[OK] Found Whisper integration file: {whisper_int_path}")
    return True

def validate_llm_planning():
    """Validate LLM planning examples."""
    print("\nValidating LLM planning examples...")

    # Check that the LLM planning file exists
    llm_plan_path = Path("../website/docs/module-4-vla/llm-planning.md")
    if not llm_plan_path.exists():
        print(f"[ERROR] File does not exist: {llm_plan_path}")
        return False

    print(f"[OK] Found LLM planning file: {llm_plan_path}")
    return True

def main():
    """Main validation function."""
    print("Starting validation of VLA (Vision-Language-Action) code examples...")

    all_valid = True

    # Validate all the VLA module files
    all_valid &= validate_whisper_integration()
    all_valid &= validate_llm_planning()
    all_valid &= validate_vla_architecture()
    all_valid &= validate_whisper_examples()
    all_valid &= validate_llm_planning_examples()
    all_valid &= validate_action_execution_examples()

    print(f"\nValidation Summary:")
    print(f"All VLA code examples validation: {'[PASSED]' if all_valid else '[FAILED]'}")

    return all_valid

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
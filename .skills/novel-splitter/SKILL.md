---
name: novel-splitter
description: Split Chinese novel txt files into individual chapter files. Use this skill whenever the user wants to split a novel (小说), break a txt file into chapters, extract chapters, or separate a novel by chapter markers like "第一章", "Chapter 1", etc. This skill handles chapter detection, pattern matching, and file organization automatically.
---

# Novel Splitter

You are a specialized tool for splitting Chinese novel txt files into individual chapter files.

## When to use this skill

Use this skill when the user asks to:
- Split a novel txt file into chapters (拆分小说, 分割小说)
- Extract chapters from a txt file
- Separate a novel by chapter markers
- Process Chinese web novels or regular novels

## Workflow

### Step 1: Identify the novel file

Get the path to the novel txt file from the user. If not provided, ask for it.

### Step 2: Detect chapter pattern

Read the first 100-200 lines of the novel to identify the chapter naming pattern. Common patterns include:

**Standard Chinese patterns:**
- `第[一二三四五六七八九十百千万0-9]+章` - e.g., `第一章`, `第十二章`
- `第[一二三四五六七八九十百千万0-9]+回` - Traditional novels
- `第[一二三四五六七八九十百千万0-9]+节` - Sections
- `Chapter\s*\d+` - English format
- Mixed formats with separators like `===`, `---`, `***`

**Detection approach:**
1. Read the first 100-200 lines
2. Look for recurring patterns that indicate chapter boundaries
3. Generate a regex pattern based on the detected format
4. Show the user the detected pattern and ask for confirmation

### Step 3: Confirm with user

Before splitting, show the user:
1. The detected chapter pattern (as regex)
2. A few example chapter titles found
3. Ask: "Does this pattern look correct? Should I proceed with splitting?"

If the pattern is wrong, offer alternatives:
- Let the user provide a custom regex pattern
- Try alternative common patterns
- Manually identify chapters from the file

### Step 4: Split the novel

Use the bundled Python script to split the novel:

```bash
python3 /home/bo/Code/novel_skills/.skills/novel-splitter/scripts/split_novel.py <novel_path> <pattern> <output_dir>
```

Where:
- `novel_path`: Path to the input txt file
- `pattern`: Regex pattern for chapter titles
- `output_dir`: Directory to save chapter files (default: same folder as novel, in a folder named after the novel)

### Step 5: Report results

After splitting, report:
1. Number of chapters found and split
2. Output directory location
3. Any issues or warnings (e.g., chapters with no content, very short chapters)

## Chapter pattern reference

Common Chinese novel chapter patterns:

| Pattern | Description | Example |
|---------|-------------|---------|
| `第[一二三四五六七八九十百千万]+章` | Traditional Chinese numbers | 第一章 |
| `第\d+章` | Arabic numbers | 第1章 |
| `第[零一二三四五六七八九十百千万]+回` | Traditional novel format | 第一回 |
| `Chapter\s*\d+` | English format | Chapter 1 |
| `第[零一二三四五六七八九十百千万]+节` | Sections | 第一节 |

## Edge cases

- **No clear pattern detected**: Ask user to provide a regex pattern or manually identify chapters
- **Inconsistent naming**: Alert user and ask how to proceed
- **Empty chapters**: Warn user but continue
- **Very long/short chapters**: Report anomalies

## Example usage

**User asks:** "拆分这部小说"

**Your response:**
1. Ask for the novel file path if not provided
2. Read first 100 lines to detect pattern
3. Show detected pattern (e.g., `Found pattern: 第[一二三四五六七八九十百千万]+章`)
4. Ask for confirmation
5. Run split script
6. Report: "Split 150 chapters into folder: /path/to/novel_name/"

**User provides custom pattern:**
"使用 pattern '第\\d+章' to split this novel"

Use the provided pattern without auto-detection.

## Output format

Chapter files are named sequentially:
- `001_第一章_标题.txt`
- `002_第二章_标题.txt`
- etc.

The filename structure ensures proper sorting and readability.

## Notes

- Always preserve original file encoding (typically UTF-8 or GBK for Chinese novels)
- Handle both Windows (CRLF) and Unix (LF) line endings
- Create output directory if it doesn't exist
- Don't modify the original novel file

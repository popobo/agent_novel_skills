#!/usr/bin/env python3
"""
Novel Splitter - Split Chinese novel txt files into chapter files
"""

import re
import os
import sys
import argparse
from pathlib import Path
from typing import List, Tuple, Optional


def detect_chapter_pattern(file_path: str, sample_lines: int = 200) -> List[str]:
    """
    Read the first N lines and detect chapter naming pattern.
    Returns a list of potential chapter patterns.
    """
    patterns = [
        (r'第[一二三四五六七八九十百千万零〇]+章.*', '传统中文章节 (第一章)'),
        (r'第\d+章.*', '数字章节 (第1章)'),
        (r'第[一二三四五六七八九十百千万零〇]+回.*', '传统回目 (第一回)'),
        (r'第\d+回.*', '数字回目 (第1回)'),
        (r'第[一二三四五六七八九十百千万零〇]+节.*', '传统小节 (第一节)'),
        (r'第\d+节.*', '数字小节 (第1节)'),
        (r'Chapter\s*\d+.*', '英文章节 (Chapter 1)'),
        (r'=+[^=]+=+', '分隔符 (===章节===)'),
    ]

    detected = []

    try:
        # Try different encodings
        content = None
        for encoding in ['utf-8', 'gbk', 'gb2312', 'utf-8-sig']:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    lines = [f.readline() for _ in range(sample_lines)]
                content = ''.join(lines)
                break
            except UnicodeDecodeError:
                continue

        if content is None:
            print(f"Error: Could not read file with common encodings")
            return []

        # Test each pattern
        for pattern, description in patterns:
            matches = re.findall(pattern, content)
            if len(matches) >= 3:  # Need at least 3 matches to be confident
                detected.append((pattern, description, len(matches)))

        # Sort by number of matches (descending)
        detected.sort(key=lambda x: x[2], reverse=True)

    except Exception as e:
        print(f"Error detecting pattern: {e}")

    return detected


def chinese_to_arabic(num_str: str) -> int:
    """Convert Chinese numbers to Arabic numerals."""
    chinese_nums = {
        '零': 0, '〇': 0,
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9,
        '十': 10, '百': 100, '千': 1000, '万': 10000
    }

    if num_str.isdigit():
        return int(num_str)

    result = 0
    temp = 0
    for char in num_str:
        if char in chinese_nums:
            val = chinese_nums[char]
            if val < 10:
                temp = temp * 10 + val
            else:
                if temp == 0:
                    temp = 1
                result += temp * val
                temp = 0
    result += temp
    return result


def split_novel(file_path: str, pattern: str, output_dir: str) -> Tuple[int, List[str]]:
    """
    Split novel into chapters based on pattern.
    Returns (number of chapters, list of warnings)
    """
    warnings = []

    # Read file with proper encoding
    content = None
    for encoding in ['utf-8', 'gbk', 'gb2312', 'utf-8-sig']:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read()
            break
        except UnicodeDecodeError:
            continue

    if content is None:
        raise ValueError("Could not read file with common encodings (utf-8, gbk, gb2312)")

    # Find all chapter matches
    matches = list(re.finditer(pattern, content, re.MULTILINE))

    if len(matches) == 0:
        raise ValueError(f"No chapters found with pattern: {pattern}")

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Extract and save each chapter
    for i, match in enumerate(matches):
        chapter_title = match.group().strip()
        chapter_start = match.start()

        # Chapter content ends at next chapter or EOF
        chapter_end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        chapter_content = content[chapter_start:chapter_end].strip()

        # Generate filename
        # Extract chapter number for sorting
        num_match = re.search(r'[第Chapter]*([\\d一二三四五六七八九十百千万零〇]+)', chapter_title)
        if num_match:
            num_str = num_match.group(1)
            try:
                if num_str.isdigit():
                    chapter_num = int(num_str)
                else:
                    chapter_num = chinese_to_arabic(num_str)
            except:
                chapter_num = i + 1
        else:
            chapter_num = i + 1

        # Clean chapter title for filename
        clean_title = re.sub(r'[<>:"/\\|?*]', '_', chapter_title)[:50]

        filename = f"{chapter_num:03d}_{clean_title}.txt"
        filepath = os.path.join(output_dir, filename)

        # Write chapter file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(chapter_content)

        # Check for anomalies
        content_length = len(chapter_content)
        if content_length < 50:
            warnings.append(f"Chapter '{chapter_title}' is very short ({content_length} chars)")
        elif content_length > 50000:
            warnings.append(f"Chapter '{chapter_title}' is very long ({content_length} chars)")

    return len(matches), warnings


def main():
    parser = argparse.ArgumentParser(description='Split a Chinese novel into chapter files')
    parser.add_argument('novel_path', help='Path to the novel txt file')
    parser.add_argument('--pattern', '-p', help='Regex pattern for chapter titles (auto-detect if not provided)')
    parser.add_argument('--output-dir', '-o', help='Output directory (default: novel_name/)')
    parser.add_argument('--detect-only', '-d', action='store_true', help='Only detect and show patterns, do not split')
    parser.add_argument('--sample-lines', '-s', type=int, default=200,
                        help='Number of lines to sample for pattern detection (default: 200)')

    args = parser.parse_args()

    if not os.path.exists(args.novel_path):
        print(f"Error: File not found: {args.novel_path}")
        return 1

    # Detect patterns
    print(f"Detecting chapter patterns from {args.novel_path}...")
    detected = detect_chapter_pattern(args.novel_path, args.sample_lines)

    if not detected:
        print("No clear chapter pattern detected.")
        print("Please provide a custom pattern using --pattern")
        return 1

    print("\\nDetected patterns:")
    for i, (pattern, description, count) in enumerate(detected, 1):
        print(f"  {i}. {description} - {count} matches")
        print(f"     Pattern: {pattern}")

    # Use best pattern or user-provided pattern
    if args.pattern:
        selected_pattern = args.pattern
        print(f"\\nUsing user-provided pattern: {selected_pattern}")
    else:
        selected_pattern = detected[0][0]
        print(f"\\nUsing best pattern: {detected[0][1]}")

    if args.detect_only:
        print("\\nDetection complete. Use --pattern to split with a specific pattern.")
        return 0

    # Determine output directory
    if args.output_dir:
        output_dir = args.output_dir
    else:
        novel_name = Path(args.novel_path).stem
        output_dir = str(Path(args.novel_path).parent / novel_name)

    # Split the novel
    print(f"\\nSplitting novel...")
    print(f"Output directory: {output_dir}")

    try:
        num_chapters, warnings = split_novel(args.novel_path, selected_pattern, output_dir)
        print(f"\\nSuccessfully split {num_chapters} chapters!")

        if warnings:
            print("\\nWarnings:")
            for warning in warnings:
                print(f"  - {warning}")

        print(f"\\nChapter files saved to: {output_dir}")
        return 0

    except Exception as e:
        print(f"\\nError: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())

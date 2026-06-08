import csv
import re
import argparse
from pathlib import Path
from typing import Optional

from docx import Document

ACTION_VERBS = [
    "requests",
    "requested",
    "invites",
    "invited",
    "encourages",
    "encouraged",
    "urges",
    "urged",
    "commends",
    "commended",
    "calls on",
    "called on",
]

def read_docx(file_path: Path) -> str:
    """Read a .docx file and return its content as a plain text."""

    doc = Document(file_path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)

def find_decision_number(text: str) -> Optional[str]:
    """Extract the decision number from the text using regex."""
    match = re.search(r"Decision\s+(\d+/[A-Z]+\.\d+)", text, re.IGNORECASE)
    return match.group(1) if match else None

def split_decisions(text: str) -> list[dict[str, str]]:
    """split a document into decision level blocks"""
    pattern = r"(?=Decision\s+\d+/[A-Z]+\.\d+)"

    chunks = re.split(pattern, text)

    decisions = []
    for chunk in chunks:
        chunk = chunk.strip()

        if not chunk:
            continue

        decision = find_decision_number(chunk)

        if decision:
            decisions.append({"decision": decision, "text": chunk})

    return decisions

def split_paragraphs(text: str) -> list[str]:
    """Split the text into candidate paragraphs."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    blocks = []
    current_block = []

    for line in lines:
        if re.match(r"^\d+\.\s+", line):
            if current_block:
                blocks.append(" ".join(current_block))
            current_block = [line]
        elif current_block:
            current_block.append(line)
            
    if current_block:
        blocks.append(" ".join(current_block))

    return blocks

def extract_mandate(paragraph: str, decision:Optional[str] = None) -> Optional[dict[str, str | None]]:
    """Extract the mandate information from a paragraph.
    Patern:
    [number]. [Action verb] [target] to [task]
    Example:
    10. Requests the secretariat to continue its efforts to further engage stakeholders in the Nairobi work programme.
    """

    clean_text = re.sub(r"^\d+\.\s+", "", paragraph).strip()

    for verb in ACTION_VERBS:
        pattern = rf"^(?:(also|further)\s+)?{verb}\s+(.+?)\s+to\s+(.+)"
        match = re.match(pattern, clean_text, re.IGNORECASE)

        if match:
            modifier = match.group(1) or "N/A"
            target = match.group(2).strip()
            task = match.group(3).strip()

            return {
                "decision": decision,
                "mandate": clean_text,
                "modifier": modifier,
                "verb": verb,
                "target": target,
                "task": task,
            }
        
    return None

def extract_mandates_from_text(text: str) -> list[dict[str, str | None]]:
    """Extract mandates from the given text."""

    mandates = []

    decision_blocks = split_decisions(text)

    for decision_block in decision_blocks:
        decision = decision_block["decision"]
        decision_text = decision_block["text"]

        paragraphs = split_paragraphs(decision_text)

        for paragraph in paragraphs:
            mandate = extract_mandate(paragraph, decision)
            if mandate is not None:
                mandates.append(mandate)

    return mandates

def extract_mandates_from_docx(file_path: Path) -> list[dict[str, str | None]]:
    """Extract mandates from a .docx file."""
    text = read_docx(file_path)
    return extract_mandates_from_text(text)

def export_to_csv(mandates: list[dict[str, str | None]], output_file: Path) -> None:
    """Export the extracted mandates to a CSV file."""
    fieldnames = ["decision", "mandate", "modifier", "verb", "target", "task"]

    with open(output_file, mode="w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(mandates)


def main():
    parser = argparse.ArgumentParser(
        description="Extract mandates from a UNFCCC decision DOCX file."
    )

    parser.add_argument("input_file", type=Path)
    parser.add_argument("output_file", type=Path)

    args = parser.parse_args()

    mandates = extract_mandates_from_docx(args.input_file)
    export_to_csv(mandates, args.output_file)

    print(
        f"Extracted {len(mandates)} mandates from "
        f"{args.input_file} and saved to {args.output_file}."
    )

if __name__ == "__main__":
    main()

# MandateExtractor: Rule-Based Mandate Extraction from UNFCCC Decision Documents

## 1. Project Overview

MandateExtractor is a Python tool for extracting mandates from UNFCCC decision documents in `.docx` format.

The United Nations Framework Convention on Climate Change (UNFCCC) holds annual meetings, known as Conferences of the Parties (COPs), where countries negotiate and adopt formal decisions on climate change issues. These decisions often contain mandates, which are instructions requiring specific actors, such as Parties, the secretariat, NGOs, or other organizations, to perform certain actions.

For example:

* Requests the secretariat to prepare a report.
* Invites Parties to submit information.
* Encourages organizations to support implementation activities.

Over time, many mandates accumulate across COP, CMP, and CMA decisions. UNFCCC staff and Party representatives need to identify what actions were assigned, to whom, and under which decision. Manually locating this information requires reading long legal and policy documents.

This project automates part of that process by extracting mandate-like paragraphs and converting them into a structured CSV table.

## 2. Scope

This tool focuses on explicit mandates that follow a common pattern:

```text
[number]. [action verb] [target actor] to [task]
```

Example:

```text
10. Requests the secretariat to continue its efforts to further engage stakeholders.
```

The list of action verbs was selected based on expert knowledge from practitioners working with UNFCCC decision documents.
All the documents are available at UNFCCC official websites [here](https://unfccc.int/documents) and United Nations Digital Library [here](https://digitallibrary.un.org).

## 3. Project Structure

```text
Project/
├── data/
│   ├── cp2011_09a02.docx
│   └── other sample input documents
├── mandates/
│   ├── __init__.py
│   └── mandates_extractor.py
├── tests/
│   ├── test_extractor.py
│   └── test_splitter.py
├── sample .csv output
├── README.md
├── requirements.txt
└── pyproject.toml
```

## 4. Installation

Clone or download the project and navigate to the project directory:

```bash
cd Project

```
Install the package locally using pip:

```bash
python3 -m pip install .
```

Install the required dependencies:

```bash
python3 -m pip install -r requirements.txt
```


## 5. How to Run the Tool


Run the extractor from the project root:

```bash
python3 mandates/mandates_extractor.py data/cp2011_09a02.docx extracted_mandates.csv
```

General format:

```bash
python3 mandates/mandates_extractor.py INPUT_FILE.docx OUTPUT_FILE.csv
```

The output CSV contains the extracted mandates.

## 6. Output Format

The output CSV contains the following columns:

| Column   | Description                                                   |
| -------- | ------------------------------------------------------------- |
| decision | The decision number, such as 6/CP.17                          |
| mandate  | The full mandate text without the paragraph number            |
| modifier | Optional modifier, such as “also” or “further”; otherwise N/A |
| verb     | The detected action verb                                      |
| target   | The actor requested or invited to act                         |
| task     | The action that the target actor is expected to perform       |


## 7. Code Explanation

### 7.1 Reading DOCX files

```python
read_docx(file_path)
```

This function reads a `.docx` file and returns the document content as plain text. Empty paragraphs are removed.

### 7.2 Finding decision numbers

```python
find_decision_number(text)
```

This function finds decision numbers such as:

```text
Decision 6/CP.17
Decision 11/CP.17
Decision 1/CMA.5
```

It returns only the decision number, for example:

```text
6/CP.17
```

### 7.3 Splitting the document into decisions

```python
split_decisions(text)
```

A single UNFCCC document can contain multiple decisions. This function splits the full document into decision-level blocks.

Example:

```text
Decision 6/CP.17
...
Decision 7/CP.17
...
```

becomes:

```python
[
    {"decision": "6/CP.17", "text": "..."},
    {"decision": "7/CP.17", "text": "..."}
]
```

### 7.4 Splitting decisions into numbered paragraphs

```python
split_paragraphs(text)
```

This function extracts numbered decision paragraphs such as:

```text
1. Requests ...
2. Invites ...
3. Encourages ...
```

It also keeps subparagraphs attached to the main paragraph.

Example:

```text
1. Requests the Global Environment Facility:
(a) To continue to provide information;
(b) To support the development of a programmatic approach;
```

is kept as one block.

### 7.5 Extracting mandates

```python
extract_mandate(paragraph, decision)
```

This function applies a rule-based pattern:

```text
[action verb] [target] to [task]
```

Example:

```text
Requests the secretariat to prepare a report.
```

Extracted result:

```python
{
    "decision": "6/CP.17",
    "modifier": "N/A",
    "verb": "requests",
    "target": "the secretariat",
    "task": "prepare a report."
}
```

### 7.6 Exporting to CSV

```python
export_to_csv(mandates, output_file)
```

This function writes the extracted mandate records into a CSV file.

## 8. Running Tests

Run all tests with:

```bash
python3 -m pytest
```

The tests check:

* whether decision numbers are detected correctly;
* whether documents are split into decisions correctly;
* whether numbered paragraphs are split correctly;
* whether simple and modified mandates are extracted correctly;
* whether non-mandate paragraphs are ignored.


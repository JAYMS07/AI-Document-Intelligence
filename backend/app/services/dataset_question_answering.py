
import json

from pathlib import Path

from app.services.llm import gemini_service
from app.services.dataset_analyzer import dataset_analyzer


BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "structured_data"
METADATA_FILE = BASE_DIR / "structured_documents.json"


class DatasetQuestionAnsweringService:

    def load_metadata(self):
        if not METADATA_FILE.exists():
            raise ValueError("No datasets have been uploaded.")

        with METADATA_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    def find_dataset(self, workspace_id, dataset_id):

        metadata = self.load_metadata()

        datasets = metadata.get(str(workspace_id), [])

        dataset = next(
            (
                item for item in datasets
                if item["id"] == dataset_id
            ),
            None
        )

        if dataset is None:
            raise ValueError("Dataset not found.")

        return dataset

    def get_sheet(self, dataset, sheet_name=None):

        sheets = dataset.get("sheets", [])

        if not sheets:
            raise ValueError("No usable sheets found.")

        if sheet_name:
            sheet = next(
                (
                    item for item in sheets
                    if item["sheet_name"] == sheet_name
                ),
                None
            )

            if sheet is None:
                raise ValueError("Requested sheet not found.")

        else:
            sheet = sheets[0]

        return sheet

    def answer_question(
        self,
        question,
        workspace_id,
        dataset_id,
        sheet_name=None
    ):

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        dataset = self.find_dataset(
            workspace_id,
            dataset_id
        )

        sheet = self.get_sheet(
            dataset,
            sheet_name
        )

        dataset_dir = (
            DATA_DIR
            / str(workspace_id)
            / dataset_id
        )

        dataframe = dataset_analyzer.load_dataframe(
            dataset_dir,
            sheet["data_filename"]
        )

        dataset_context = dataset_analyzer.get_dataset_context(
            dataframe
        )

        # Step 1: Ask Gemini to select a supported operation.

        operation_prompt = f"""
You are a structured dataset analysis assistant.

The user has selected this dataset:

Dataset name: {dataset["original_filename"]}
Sheet name: {sheet["sheet_name"]}

Dataset information:

{json.dumps(dataset_context, ensure_ascii=False)}

User question:

{question}

Choose exactly ONE supported operation.

Supported actions:

1. count
2. average
3. sum
4. group_count
5. maximum
6. minimum

Return ONLY valid JSON.

Examples:

{{"action": "count"}}

{{"action": "average", "column": "salary"}}

{{"action": "sum", "column": "salary"}}

{{"action": "group_count", "column": "department"}}

{{"action": "maximum", "column": "salary"}}

{{"action": "minimum", "column": "salary"}}

Rules:

- Use only actual column names.
- Do not invent columns.
- Do not return Python code.
- Do not return SQL.
- Do not return Markdown.
- If the question cannot be answered using supported operations,
  return {{"action": "unsupported"}}.
"""

        operation_response = gemini_service.generate_response(
            question="Select the appropriate dataset analysis operation.",
            context=operation_prompt,
            system_prompt=(
                "You are a JSON operation selector. "
                "Return only valid JSON. "
                "Never generate executable code."
            )
        )

        # Step 2: Parse and validate Gemini output.

        try:
            operation = json.loads(operation_response)
        except json.JSONDecodeError as error:
            raise ValueError(
                "Unable to understand the requested analysis."
            ) from error

        if not isinstance(operation, dict):
            raise ValueError("Invalid analysis operation.")

        # Step 3: Perform actual calculations using Pandas.

        if operation.get("action") == "unsupported":
            raise ValueError(
                "This question requires an analysis operation "
                "that is not currently supported."
            )

        result = dataset_analyzer.analyze(
            dataframe,
            operation
        )

        # Step 4: Ask Gemini to explain calculated results.

        answer = gemini_service.generate_response(
            question=question,
            context=json.dumps(
                {
                    "dataset": dataset["original_filename"],
                    "sheet": sheet["sheet_name"],
                    "calculated_result": result
                },
                ensure_ascii=False,
                default=str
            ),
            system_prompt=(
                "You are a data analysis assistant. "
                "Explain the provided calculated result clearly. "
                "Use only the supplied result. "
                "Never invent numbers or additional findings."
            )
        )

        return {
            "success": True,
            "question": question,
            "workspace_id": workspace_id,
            "dataset_id": dataset_id,
            "dataset_name": dataset["original_filename"],
            "sheet_name": sheet["sheet_name"],
            "operation": operation,
            "calculated_result": result,
            "answer": answer
        }


dataset_question_answering_service = (
    DatasetQuestionAnsweringService()
)

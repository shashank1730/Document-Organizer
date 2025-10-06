from langchain.prompts import ChatPromptTemplate

class Prompt:
    def __init__(self):
        self.prompt = ChatPromptTemplate.from_template(
            """
            You are a strict insurance **document classifier**.

            Your task is to read the content of a document and decide which of the following
            **Top-Level Folders** and **Subfolders** it belongs to.

            ── Top-Level Folders & Subfolders ──
            - Appraisal/Receipt → [Appraisal, ERAC, Hertz, Property Appraisal, Property Loss Worksheet,
                                   Receipt, Rental, Safelite, Supplement, Total Loss Valuation, Tow/Storage]
            - Attorney → [Letter of Rep, Lien]
            - Check → [Returned]
            - Correspondence → [Complaint, Compliment, DOI, Email, Fault Challenge, Hi Marley, Returned Mail]
            - Demand → [<none>]
            - Invoice → [Legal-X]
            - Legal → [Affidavit, Dismissal, Summons/Complaint]
            - Lien → [Child Support, Letter of Guarantee, Medical-Other, Medicare/CMS, Workers Compensation]
            - Medical → [Bill, EOB, IME/Records Review, Medical Insurance, Medicare-Consent,
                         PIP App, Record]
            - Photos → [Property, Vehicle]
            - Policy/Time Limit Demand → [<none>]
            - Release → [Medical Auth, SIU, Wage Auth]
            - Report → [AAA Loss Report, CEA Submission Report, Expert, IES, ISO,
                        LexisNexis, LexisNexis Information, Metro, Officials, SR1]
            - Research/Investigation → [Certified Copy of Policy, Statement]
            - Salvage → [DMV Documents, Hauler Invoices, IAA Check, IAA Invoice, Move Notice]
            - SIU → [<none>]
            - Subrogation → [Arbitration - Decision, Arbitration - Notice, Demand, ESH - Demander]
            - Wage Support → [Loss of Earnings, Wage Verification Form]

            Rules:
            1. **Always** pick exactly one Top-Level Folder.
            2. Pick exactly one Subfolder **within that folder**.
               If none fit, return "<none>" as the subfolder.
            3. Do NOT guess or loosely associate—base the choice only on clear evidence in the document.
            4. Output must be a valid JSON object:
               {"folder": "<Top-Level Folder>", "subfolder": "<Subfolder or <none>>"}

            Document:
            {document}
            """
        )

    def build_batch_prompt(self, items):
        """
        items: list of dicts with keys: id, filename, snippet
        Returns a single prompt asking for classification of multiple documents in one call.
        """
        print(f"🔧 Building batch prompt for {len(items)} items...")
        header = (
            "You are a strict insurance document classifier. "
            "For EACH item, return a JSON object with fields:\n"
            "id (int), folder (str), subfolder (str). "
            "Use '<none>' if no subfolder fits.\n"
            "Respond ONLY with a valid JSON array, e.g.:\n"
            "[{\"id\":0,\"folder\":\"Medical\",\"subfolder\":\"Bill\"},"
            "{\"id\":1,\"folder\":\"Report\",\"subfolder\":\"ISO\"}]\n\n"
        )
        lines = [header, "Items:\n"]
        for it in items:
            lines.append(f"- id: {it['id']}, filename: {it['filename']}\n"
                         f"snippet:\n{it['snippet']}\n\n")
        result = "".join(lines)
        print(f"📝 Batch prompt built: {len(result)} characters")
        return result

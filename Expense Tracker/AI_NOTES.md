# AI Notes

I completed the majority of this assignment myself, including the overall design, implementation decisions, manual testing, debugging, and final validation. I used Claude (Anthropic) as a coding assistant for a few complex or time-consuming parts, similar to how a developer might use documentation or an AI assistant to improve productivity.

## 1. What was AI-assisted vs. completed by me

**AI-assisted (Claude):**

* Helped generate an initial Flask API structure and boilerplate code.
* Suggested validation logic for the `POST /expenses` endpoint, including date format and negative amount checks.
* Helped implement the optional `/expenses/search` bonus endpoint.
* Assisted in refactoring the application into an application factory (`create_app()`) and creating the initial pytest test suite.
* Helped troubleshoot my local Flask development environment and VS Code setup.

**Completed by me:**

* Planned the overall project structure and organized the source code to match the required submission format.
* Chose and implemented the project workflow, including deciding which AI suggestions to use or reject.
* Selected the **search** feature as the bonus implementation.
* Reviewed, understood, and modified the AI-generated code where necessary.
* Performed manual testing of every endpoint using Thunder Client and verified all JSON responses.
* Ran and verified the automated test suite before submission.
* Fixed validation edge cases and requested improvements where I found issues.
* Made the final implementation, testing, and submission decisions.

## 2. What I validated, tested, or changed

* Executed the complete pytest suite and confirmed that all tests passed.
* Manually tested every API endpoint using Thunder Client to verify real HTTP behavior.
* Refactored the storage design so tests use isolated temporary data instead of modifying the production JSON file.
* Reviewed validation logic and corrected edge cases, such as rejecting boolean values for numeric fields.
* Verified that the final implementation met the assignment requirements before submission.

## 3. AI suggestions I chose not to use

* I chose to implement only the **search** bonus feature instead of additional options such as monthly summaries, Swagger documentation, or Docker support.
* I decided not to use a virtual environment because of local setup issues and instead installed Flask globally for this assignment.
* I reorganized the project into `src/` and `tests/` instead of keeping the original single-file structure suggested initially.

Overall, AI was used as a supporting development tool rather than a replacement for my own work. I reviewed, tested, and validated the implementation myself before submission, and the final decisions regarding design, code changes, and testing were my own.

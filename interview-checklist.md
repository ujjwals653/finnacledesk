# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The Architecture of this project is a compiled webpage running using uvicorn on localhost connect to fastAPI backend that calls Gemini model 3.5 flash and logs trace using @tracable on Langsmith using boths API keys. The handle() function in the handler.py handle all the chat input and output. The guard.py file implements hard-coded python code gaurdrails to stop malicious attempts before sending to save AI tokens. The RAG pipline provides the extra context based on which user is chatting. The project also has MCP server using FastMCP which has two tools: search_handbook and get_my_expense_claims. The project also uses hmac for secure manager approval. The project is also setup with github actions to verify if each commit works correctly or fails.
2. The unit test test_module2.py has fake data with predictable behaviour which is used for testing if the RAG is working correctly or not. We also have edge cases testing found_rule_ids(). We are checking the number of indexes to to match to how many rules are there in the handbook
3. If the metadata or context is missing employee ID the tool returns an error. If it has a ID not in the csv, it return Empty string. If the user's question contains other employee's ID show access deny and don't send the prompt to Gemini. We are checking this using regex from re library. For avoiding prompt injection in photos we are using gemini to first read the text from image and find any suspicious content and return in standard JSON format. The JSON object is passed to decide_claim() which decides if the claim should be approved, reject or sent for review to manager. The Manager approves or rejects a claim that is marked for review, the review decision has payload in format claim_id.decision.hmac. The hmac of the claim id and decision is generated from a approval key that only the desk has.
4. When the Gemini API fails the @retry decorator automatically retries 3 times waiting 1s, 2s and 4s resp. If all attempts fail, we raise GeminiAPIError, handler catches this error and displays a friendly message to the user.
5. The model recieve the user's question and user context which is user's context which is information of the user. The asker's identity is never taken from the question only from the context. The .env are also never sent. The model also recieve's top 5 passages from the handbook matching the question's embedding which we got from the gemini-embedding-2.
6. The data structure we are using is vector embeddings which are high-dimentional vectors. These are more efficient compared to standard table based databases for the AI. We are also using LangGraph which uses graph like structure where nodes are model and tool, and another node is condition. We are only running the model->tool loop 4 times max or until the model doesn't request tool anymore and then responding. For looking up vendor we are using hash sets to get if a employee has submitted claim on a particular date. The sets store the (vendor_name, date) tuple in the set. The vendor name is normalized too. The manager approval is backed by a sha256 hmac signed by approval.key that only the desk has. The hmac is checked using hmac.compare_digest(), so the time taken doesn't reveal how many characters matched.
7. For a normal chat answer cost around 570 tokens. Each tool call from 1000 to 1500 tokens. Each image read costs around 1500 tokens. The eval test in Github Action take aroung 40 seconds.
8. I built all modules from 1-6 provided in the deployproAI project course in 3 days period. I built the whole project using G.U.I.D.E. AI-Software Development Practice provided by deployproAI.
    - In module 1: We wrote call_gemini() which connects FinnacleDesk to Gemini's API. Added retry logic with exponential backoff. We also ensure all calls are traced to Langsmith which is how we tracked how much tokens each answer costs.
    - In module 2: We built RAG over Handbook so the desk answers from the company's hadbook instead of Gemini's memory. We Implemented three functions: split_into_rules() to parse the handbook into individual rules, search() to find the closest passages using embeddings and Chroma, and found_rule_ids() to show only the rule IDs that were actually found
    - In module 3a: We add the first tool which is get_my_expense_claim in the MCP server. The tool reads who is asking from the system not from the AI model.
    - In module 3b: We built the agentic loop using LangGraph. Implemented guard.refusal_for() to block questions about other employees' claims before any AI call happens.

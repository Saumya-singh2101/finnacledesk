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

## Module 1
1.Walk me through your architecture. Why this many parts?
Ans-We are creating Finacledesk which is a modular architecture where each component has different responsibilities. The UI handles user interaction, main.py the API requestes,gemini_client.py communicates wth the Gemini ,manages token usages

Having different components ensures separation of concerns making it easy to debug and maintain the integrity of the code later at different stages without affecting the entire system

2.What happens when the model's API fails or limits you?
Ans-We would use exponential backoff in which there is a certain amount of waiting period between each requests we send for retrying after it failed . At the end the GeminiAPIError will render a user-friendly message like Please Try Later , ensuring graceful degredation

3.What data goes to the model, and should it?
Ans-
The user message and the system instructions which mainly refers to teh expectation , the role and the proper context to be given to an agent to build that particular part of the feature.

4.What does one answer cost, and how slow is it?
Ans-One answer costs tokens depending upon the input and output tokens,here it is actually being traced by LangSmith. 

 
5-What did you build, and how did you work?
Ans:I have built the GeminiAPI integration in the finacle desk using G.U.I.D.E principles where we took care of the latency,the token generation ,how the failures are being handled .Kiro introduction of how exactly the requirements,reviewig plan , the verification questions all these actually helped in building that one snippet of the code step by step with proper preview than just giving one  simple block of code.

## Module 2

1 How do you know the AI's answer is right?
Ans-This time with each of the replies given there is a metadata is attached siting the resource and the rule from the company's handbook which it has referred to give the answer of the user's queries rather than a random answer by assumption.


2.Which data structure or algorithm does your system rely on, and why?
Ans-Vector embeddings,ChromaDB,Cosine similarities ,Top K retrival 

Vector embeddings are the numerical representations of the text
ChromaDB is the vector database that is actually storing the embeddings 
Cosine similarities check how similar are the query of the user and the answer from the handbook based on the semantic search
Top-K retrival retrives the most appropriate reference to the Gemini for the further process


3.What did you build, and how did you work?
Ans-We have built a RAG systsem for the company's finance handbook where individual rules are converted into embeddings and stored in ChromaDB.Using cosine similarity,relevant rules are retrived and passed to Gemini .We have followed the G.U.I.D.E principles for requirements,planning,implementation and testing.

## Module3a

1-Walk me through your architecture. Why this many parts?
Ans FinnacleDesk follows a modular architecture where handler.py handles user queries,ChromaDB stores and retrives handbook embeddings ,the UI handles user interaction, main.py the API requestes,gemini_client.py communicates wth the Gemini ,manages token usages,MCP provides tools to access the employee-specific information.

2-What is the agent not allowed to do, and how is that enforced?
Ans-The agent is not allowed to access another employee's expense claims.This is enforced by giving get_my_expense_claims no input parameters from the AI model.


3-What data goes to the model, and should it?
Ans
The model receives the user's query and passage from the relevant handbook passages.Once the agent is integrated it can recieve the authenticated employee's own expense claims through MCP.Only releveant and authorized data should be shared following the prinicple of minimization.


4-What did you build, and how did you work?	
Ans
In Module 3a,I implemented the get_my_expenses_claims tool using FastMCP,which retrives employee-specific expense claims from a CSV file and returns them in JSON format.I have followed G.U.I.D.E principles.

## Module3b
1-Walk me through your architecture. Why this many parts?
ans-Module3b consists of the security guard and a LangGraph-based agent.The guard validates requests before AI execution,while the agent connects model and tool nodes through conditional edges

2-What is the agent not allowed to do, and how is that enforced?
ans-The agent cannot access other employees' expense claims or exxceed 4 ai calls  per request.A regex-based guard detects unauthorized staff ids,while mcd provided asker_id for data acess


3-Which data structure or algorithm does your system rely on, and why?
ans-The system uses langgraph's stategraph,a directed graph with nodes and conditional edges.This enabled a structured state management and controlled routing

4-What did you build, and how did you work?	
ans-i implemented a security guard in guard.py and a tool calling agent in agent.py using LangGraph.I followed the G.U.I.D.E workflow with Kiro,verifiying requirements and reviewing the plans.


## Module 4

1-What is the agent not allowed to do, and how is that enforced?
Ans The AI is not allowed to approve or reject expense claims independetly.Gemini only extracts reciept information ,while deterministic Python code enforces financial rules

2-Which data structure or algorithm does your system rely on, and why?
AnsThe system uses a hash set of normalized tuples to detect the dupicate claims.
It provides an average of O(1) lookup complexity,making the duplicates efficiently to be handled when the number of claims increases.

3-What does one answer cost, and how slow is it?
Ans The claim decision function incurs no additional AI API cost beacuse it runs entirely in Python.Only receipt extraction requires a Gemini API call..Exact cost and latency depend on token consumption and measured execution time.

4-What did you build, and how did you work?
Ans  I implemented decide_claim() function in claim_rules.py to validate meal limits,submission deadlines and duplicate claims,it determines whether a claim is approved,refused or sent for the manager review.


## Module 5
1- What is the agent not allowed to do, and how is that enforced?
Ans The agent cannot independently approve claims it requires a manger's review.This is enforced through Human-in-the-Loop approval,HMAC-signed tokens.

2-Which data structure or algorithm does your system rely on, and why?
Ans The system uses HMAC-SHAH256 for token integrity , constant-time comparison to mitigate timing attacks,and atomic sql updates to prevent  race conditions

3-What did you build, and how did you work?
Ans We implemented four functions in links.py for signature generation, token creation, validation and decision recording.I have followed the G.U.I.D.E workflow using Kiro and validated the implemetation.




## Module6
Walk me through your architecture. Why this many parts?
ans the architecture consists of scenarios.yaml for defining evaluation cases,test_eval.py for executing them, model_mode.py for managing live,record and replay modes , and Github actions for automated CI.This separation ensures modularity , reproducibility and indepenedent testing

How do you know the AI's answer is right?
ans We use predefined evaluation scenarios with expected outomes and compare the, against the system's actual responses.We also measure task sucess and hallucination rate,while Github Action helps detetct regressions whenever the code is pushed

What does one answer cost, and how slow is it?
ans In replay mode,the API cost is zero because previdously recorded gemini responses are reused without making live API calls.The evaluation report measures latency and cost to monitor system performance

What did you build, and how did you work?
ans I added two evaulation scenarios in scenarios.yaml
1) normal reciept automatically approved
2) a prompt injected recipet that requires a manger review.
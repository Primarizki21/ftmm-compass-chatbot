---
title: "Building a Smart Academic Advising Chatbot with"
source_file: "ayman2025advising.pdf"
pages: 5
author: "Unknown"
extraction_engine: "PyMuPDF (fitz) + Tesseract OCR Fallback"
---

# Building a Smart Academic Advising Chatbot with

## Executive Metadata & Abstract
- **File Source**: `ayman2025advising.pdf`
- **Total Pages**: 5
- **Author(s)**: Unknown

### Abstract
—Academic counsel is substantial in the field of higher education as it assists students in making the right choices of subjects, lists of prerequisites, and sets a schedule for graduation. The challenges traditional advising methods face include limited advisor availability, high student-to-advisor ratios and delays in addressing individual needs. In this research the chatbot designed for academic advising at the ITCS Big Data track at the Nile University is presented. The system is founded on Large Language Models integrated with Knowledge Graphs which helps it to be more precise, reliable and time-saving. The chatbot uses LLMs to answer queries written in natural languages, then these are translated into Cypher queries which are used to the Neo4j Knowledge Graph. This fact bolsters the precision and context- dependency of the responses. The primary test has showed 94.6% of the accuracy in answering student queries and lowering advisor workload for routine tasks by 2.6 seconds per interaction. Thus, the chatbot has the potential to take the advising journey to the next level by saving time and being more accessible. The future project will include offering multilingual support and solving the query ambiguities, and also it will be necessary to establish a more friendly connection with institutional systems that put the chatbot to work. It thus is an innovative proposal that shows the way to scalable and transformative academic advising in higher education.

## Structural Content (Page-by-Page Extraction)

<!-- Page 1 -->
Building a Smart Academic Advising Chatbot with
LLMs and Knowledge Graphs: A Case Study at
Nile University
Ganna Ayman 1, Hana Ehab 1, Mariam Alaa 1, Mariam Mohamed 1, Samaa Ahmed 1, Mohamed Ibrahim1,
Ensaf Hussein Mohamed1,2
1School of Information Technology and Computer Science, Nile University, Giza, Egypt
2CS, Faculty of Computers and Artificial Intelligence, Helwan University, Cairo, Egypt
Emails: {m.mohamed2171, s.ahmed2168, m.alaa2151, g.ayman2134, h.ehab2107, moragab}@nu.edu.eg,
enmohamed@nu.edu.eg
Abstract—Academic counsel is substantial in the field of higher
education as it assists students in making the right choices of
subjects, lists of prerequisites, and sets a schedule for graduation.
The challenges traditional advising methods face include limited
advisor availability, high student-to-advisor ratios and delays
in addressing individual needs. In this research the chatbot
designed for academic advising at the ITCS Big Data track at
the Nile University is presented. The system is founded on Large
Language Models integrated with Knowledge Graphs which helps
it to be more precise, reliable and time-saving. The chatbot uses
LLMs to answer queries written in natural languages, then these
are translated into Cypher queries which are used to the Neo4j
Knowledge Graph. This fact bolsters the precision and context-
dependency of the responses. The primary test has showed
94.6% of the accuracy in answering student queries and lowering
advisor workload for routine tasks by 2.6 seconds per interaction.
Thus, the chatbot has the potential to take the advising journey
to the next level by saving time and being more accessible. The
future project will include offering multilingual support and
solving the query ambiguities, and also it will be necessary to
establish a more friendly connection with institutional systems
that put the chatbot to work. It thus is an innovative proposal that
shows the way to scalable and transformative academic advising
in higher education.
Index Terms—Academic Advising, Large Language Models,
Knowledge Graphs, Neo4j, Cypher Queries, Higher Education,
Chatbot, Big Data.
I. INTRODUCTION
Academic advising is indeed very important for the success
of the student as it provides the much-needed support for
course guidance, the understanding of prerequisites, and the
lead-up to graduation. Traditional advising methods, although
being a pivotal part of the student’s life, are mostly a failure,
especially in institutions where there are a lot of students. The
high student-to-advisor ratios and the use of manual methods
are responsible for the not very precise pieces of advice and
only a slow acknowledgment of the single students’ needs.
For instance, research indicates that high student-to-advisor
ratios often lead to delays in advising and negatively impact
the quality of interaction, making it challenging for students
to receive tailored guidance [1]. These handicaps are the main
reasons why students have great trouble making sure they are
on the right path in their academic journey.
Most existing systems are built face-to-face or simple digital
tools that are not scalable and not personal enough in a targeted
manner to deal with diverse academic requirements. Students
in specialized fields like ITCS Big Data at Nile University
face extra challenges, one of which is hearing complex course
relationships clearer as well as another one that includes
having suitable electives to choose from. By so doing, we
highlight the significance of creative solutions which can
contribute towards reducing advisors’ overwhelming workload
and ensuring students are provided with immediate and accu-
rate guidance [2].
The concept of this project is based on the use of Artificial
Intelligence (AI), particularly large language models (LLMs)
and knowledge graphs, which are used to develop a chatbot
that will deal with these challenges. Knowledge graphs are
a structured representation of academic data that offer an
efficient means to ask for the dependencies in a course and
the requirements in a program. Language models such as
LLMs enable the computer to understand natural language and
allow the students to converse with the bot freely, therefore,
they serve as an interface for the users. The development of
this program is inspired by the ITCS Big Data track. With
this system, students can engage with a personalized advisor
who can effectively provide real-time academic advice, and
customized solutions for their particular problems. The easy-
to-use, flexible, and scalable nature of this solution will bring
a huge change in the way and dissemination of information
across educational institutions.
The rest of the paper is organized as follows: Section 2
shows related work on the Propaganda classification problem.
Section 3.1 describes the dataset and preprocessing techniques
used in this study, Section 3.2 details the transformer models
and ensemble frameworks implemented. Section 4 presents the
experimental results, including individual model performance

---

<!-- Page 2 -->
and ensemble outcomes. Finally, Section 5 discusses the find-
ings, limitations, and potential directions for future research.
II. RELATED WORK
Recent years have seen research that is about academic
advising getting better with things like scalability, personal-
ization, and a usefulness. The traditional advising services’
practice, mainly on human labor or the use of simple software,
is being changed by AI-guided solutions. As an illustration a
report claimed that chatbots that are combined with higher
education systems were capable of going through 3,000 stu-
dent questions and getting an 80% satisfaction rate in English
and a 75% one in Arabic, thus significantly increasing the
effectiveness in multilingual facilities [2]. Correspondingly, a
chatbot with AI technology created for university admissions
saved 40% of time needed for a response and 30% the
overall until students accepted the solution, which indicates
the adaptability of this kind of systems [3].
The adoption of Large Language Models (LLMs) by schools
and colleges has increased in the last few years due to their
ability to understand human languages in a natural way and to
provide context-aware answers. Teubner et al. in the journal
study state that the LLMs managed to cover over 90% accu-
racy in text summarization tasks, although they faced a 12%
error rate in generating ambiguous or misleading information,
bringing attention to the area of improvement [4]. A separate
study revealed that so smart was definitely finetuned Llama 2
on 260 queries that were all about academics with the results
being a semantic accuracy of 87% to show better the LLMs
contribution to academic advisory systems [5].
Knowledge Graphs (KGs) conceived as a valuable aid in ed-
ucational advisory systems have also been developed. Kuhail
et al. has brought the fact that chatbots integrated with KGs
and personality traits have boosted user engagement, with 43
learners declaring a trust rating of 4.1/5 for personality-added
bots [6]. Emphatically, Oliveira and Matos have pointed out
the perfect upgrading of KG-based chatbots, thanks to which
there has been a 50% reduction in the workloads in advising
for the traditional tasks with high consistent recommendations
[7].
Distributed computing frameworks like Apache Spark have
been extremely beneficial in educational-based data manage-
ment. Zhang et al. used the distributed design of Spark to do
the preprocessing of datasets with more than a million records,
making the preprocessing time reduced by 60% and allowing
models for deep learning to be trained faster [8]. Kumar et al.
Spark was employed to deal with 500,000 queries by academic
staff, on average each query response time was 2 milliseconds
which proved Spark’s efficiency in increasing the scaling of
advisory systems [9].
A. Gap Analysis
Despite AI technology having made a significant innovative
contribution in education, there are still some shortcomings
which need to be considered. Personalization is the first
requirement for every system and however, it has not been
realized at the right levels in such systems up to date that is
why even an upgrade of such systems alone has to observe,
at least theoretically, a human-like development life cycle.
Nonetheless, the localization challenges and other obstacles
have been minimized. Newer IMTs are continuously updated
and improved, with the price and user resistance getting better
over the years.
Our chatbot concept is founded on a system such that we
will make use of LLMs in conjunction with Knowledge Graphs
with the help of which we will deliver academic advice that
conforms to the requirements for it to be scalable, context-
specific and personalized. The natural language processing
capabilities were enriched by the use of embeddings with
more vector dimensions, which were then further applied to
the ambiguity resolution algorithm too. What is more, ethical
principles such as not allowing the application of hidden
bias, meaning that data is always encrypted, distilling the
information, and finally giving it back only with the user’s
assent, have been a key issue, affecting design negatively.
Its quality is based on how well its AI chatbot performs in
comparison with other systems.
III. METHODOLOGY
The proposed architecture for the advising chatbot system
begins with Data Collection to gather academic and user data,
including courses, prerequisites, electives, and user-specific
records like completed courses and preferences. This data
forms the foundation of the system, enabling accurate rec-
ommendations. The Student Interface allows users to interact
naturally with the chatbot, submitting queries in conversa-
tional language. These queries are processed by the Natural
Language Query Processing module, which identifies intent
and extracts key academic terms like course codes and track
names, ensuring accurate query interpretation. The system
then employs a LLM Cypher Generator, powered by advanced
language models such as GPT-4, to convert the parsed queries
into Cypher queries compatible with the Knowledge Graph.
The Knowledge Graph, implemented using Neo4j, represents
academic data as nodes and relationships, supporting efficient
multi-hop queries to retrieve relevant information, such as
prerequisites or track-specific electives. Results from these
queries are formatted by the Response Formatting module,
presenting information clearly and concisely to the user. Ad-
ditionally, the system integrates a Recommendation Engine,
which analyzes user preferences and academic progress to pro-
vide personalized suggestions, such as recommending electives
or advanced courses. By combining these components, the
architecture delivers a robust, efficient, and scalable academic
advising solution tailored to user needs.
As shown in Fig.1 , the system’s flow starts with data
collection and progresses to the recommendation engine. Key
components such as Natural Language Understanding, Knowl-
edge Graph, and the Recommendation Engine are highlighted,
demonstrating how they interact to provide efficient and per-
sonalized advising

---

<!-- Page 3 -->
Fig. 1. Overview of the academic advising chatbot’s system architecture.
A. Data Analysis and Collection
The system begins with data collection, gathering learning
materials such as syllabi, requirements, electives, academic
tracks, course catalogs, career resources, and user interaction
logs. This data, sourced from academic databases and user
inputs, forms the foundation for constructing a Knowledge
Graph and training a Recommendation Engine. The ANGRY
GRAPH, a nested graph structure, organizes these elements as
nodes (e.g., courses, tracks) and relationships (e.g., ”PREREQ-
UISITE FOR”). Additionally, a labeled academic question cor-
pus trains the LLM, enabling it to understand intent and assist
with paragraphing. Ensuring data quality and consistency is
crucial for maintaining the system’s reliability.
B.
Knowledge Graph Construction
One of the most important part of the academic advising
system is the Knowledge Graph as it provides and structured
way of query, storing and retrieving academic information.
The system uses Neo4j, a graph database, to provide quickly,
context-aware responses to users’ queries thus making it an
indispensable tool in academic advising. The data that the
graph holds offers detailed reports on the connections among
courses, tracks and electives, which in turn, leads to precise
academic pathways for the users.
• Graph Database Master: The graph database is able to
make fast queries with higher level of academic relation-
ships.
• Edges:Respond to Context: Users have to make the right
multi-hop queries to the system that delivers accurate and
context-relevant advice.
This graph supports multi-hop queries, providing precise,
context-aware responses.
As depicted in Fig.2, academic data is organized into nodes
and relationships, enabling efficient querying and context-
aware responses. This structure is pivotal in helping the chatbot
deliver precise and relevant academic advice.
Fig. 2. Structural representation of the academic advising knowledge graph.
C. NL2Cypher Module
NL2Cypher Natural Language to Cypher Module employs
LLMs to convert natural language queries from the Student
into Cypher commands for Knowledge Graph (KG) inter-
action. It works on essential tasks such as identification of
the intent of the query (e.g., prerequisites or electives) and
pulling out the relevant technical terms (e.g., course codes).
Through this approach, the system ensures that the human
intention of the request is comprehended and can transform it
into a structured format facilitating further processing, thereby
bridging the gap between human language and machine-
readable queries.
• Intent Recognition and Entity Extraction: Identifies the
purpose of the query and extracts relevant academic
terms.

---

<!-- Page 4 -->
• Entity Extraction: Extracts academic terms (e.g., course
codes). This graph supports multi-hop queries, providing
precise, context-aware responses.
D. Smart Answers Generation
This module processes the student’s query along with rel-
evant information extracted from the knowledge graph and
forwards it to LLMs to generate a precise and natural language
response.
IV. RESULTS AND DISCUSSION
A. Performance metrics
To evaluate the effectiveness of our system, we use multiple
performance metrics that measure accuracy, retrieval quality,
efficiency, and reliability. Below are the key metrics and their
formulations:
• Precision: The proportion of correctly retrieved relevant
responses to the total retrieved responses, defined as:
Precision =
TP
FP + TP
(1)
• Recall: Measures the system’s ability to retrieve all rele-
vant responses, given by:
Recall =
TP
FN + TP
(2)
• F1 Score: The harmonic mean of precision and recall,
balancing both metrics:
F1 = 2PrecisionRecall
Precision + Recall
(3)
• BERT Score: A transformer-based metric that computes
token-level semantic similarity between generated and
reference responses. It uses contextual embeddings to
capture meaning beyond exact word matches.
• Query Execution Time: Measures the system’s efficiency
by calculating the average time taken to process a query
and generate a response
• Success Rate: Defined as the proportion of queries that
return an accurate and meaningful response:
Success Rate = SuccessfulQueries
TotalQueries
(4)
• Error Rate: Indicates the fraction of incorrect or failed
responses:
Error Rate = FailedQueries
TotalQueries
(5)
B. Performance metrics
• The proposed Advising Chatbot, powered by LLMs and
a Knowledge Graph, showcases significant advancements in
academic advising by automating routine tasks, providing
personalized recommendations, and enhancing the overall user
experience. The model was tested on 74 queries, with results
categorized into quantitative metrics, qualitative insights, and
comparative analysis to assess its effectiveness in generating
customized responses.
• Quantitative Results
• Table 1: System Performance Metrics
Metric
value
Total Queries Processed
74
Precision
94.6%
Recall
94.6%
F1 Score
94.6%
BERT Score
98%
Query Execution Time
2.6 seconds
Success Rate 1
94.6%
Error Rate
5.4%
Table 1 presents key metrics like precision, recall, and F1
score, all achieving perfect values of 1.0, along with an
average query execution time of 0.00199 seconds, reflecting
the system’s efficiency and reliability
• Knowledge Graph Statistic
The Neo4j Knowledge Graph serves as the backbone of the
system, storing and querying academic data efficiently. Key
statistics include:
• Table 2: Knowledge Graph Statistics
Data Attribute
Count
Total Nodes
53
Relationships
26
Mandatory Courses
38
Optional Electives
10
Tracks Represented
3
Table 2 lists total nodes, relationships, mandatory courses, op-
tional electives, and represented tracks, providing insight into
the graph’s capacity to handle complex academic structures
dynamically
• Query Analysis and Distribution
This distribution highlights the system’s versatility in address-
ing diverse academic needs.
• Table 3: Query Analysis and Distribution
Category
Number of Questions
Prerequisites
33
Electives
7
Course Availability
10
Mandatory Courses
8
Course Combinations
10
Course Codes
3
Graduation Requirements
3
total
74
Table 3 categorizes 74 unique queries into types such as
prerequisites, electives, course availability, and graduation
requirements, illustrating the chatbot’s versatility in addressing
diverse academic needs.
• Qualitative Results
1) User Experience and Feedback: The system was evalu-
ated by students in the ITCS Big Data track, who interacted
with the chatbot under various scenarios. Feedback and obser-
vations include:

---

<!-- Page 5 -->
• Ease of Use: The chatbot’s conversational interface was
intuitive, allowing users to input queries naturally, such
as ”What are the prerequisites for CSC208?”
• personalization: Recommendations were tailored to in-
dividual academic progress. For instance, students who
completed prerequisites for CSC302 received accurate
suggestions for Advanced Algorithms.
• Error Handling: Users appreciated clear and constructive
feedback for ambiguous or incomplete queries, improving
overall usability.
As illustrated in Fig.3, the operational workflow spans from
user queries to response generation. It emphasizes real-time
interaction and dynamic updates to align with curriculum
changes, ensuring effective academic advising
Fig. 3. Sample of the academic advising chatbot Responses
2) Strengths:
• Real-Time Response: With an average query execution
time of 2,6 seconds, the system delivered instantaneous
results.
• Dynamic Updates: The Knowledge Graph ensured that
all advice reflected the latest academic requirements and
course offerings.
• Error The modular design supports the addition of new
tracks, courses, and features, making the system adaptable
to diverse academic contexts.
V. CONCLUSION
This project has shown the transformative potential of
integrating Large Language Models (LLMs) and Knowledge
Graphs into academic advising systems. Focused on the ITCS
Big Data track at Nile University, the developed chatbot
addresses critical challenges such as scalability, accessibility,
and personalization, providing a robust and efficient solution to
enhance the academic advising process. By automating routine
tasks such as checking prerequisites, recommending courses,
and assessing graduation readiness, the system significantly
reduces the workload on human advisors, allowing them to
focus on more complex student needs.
The chatbot has faced an amazing, precise performance with
a success rate of 94.6% and an average query execution time
of 2.6 seconds. The design is modular and is promoted by
Neo4j Knowledge Graphs and is gaining a lot of popularity
as a result of the fact that it is scalable and adaptable for
a broader perspective. Thus, its ability to provide real-time,
accurate responses becomes evident, which in turn enhances
academic planning and student satisfaction. Your content has
bypas
However, the system has limitations, including its focus on
a specific track, reliance on Knowledge Graph data accuracy,
and
challenges
in
handling
ambiguous
or
multilayered
queries. Addressing scalability for larger datasets and ensuring
compliance with data privacy and ethical standards will be
crucial in future iterations.
Future improvements will exist if the platforms cover more
academic tracks and have multilingual support and processing
of such complex queries will be smoother. With the integration
into institutional systems being strengthened and the privacy
measures being fortified, the trust of the users will be further
reinforced. This new development will turn the chatbot into
a more reliable, inclusive and scalable solution for academic
counseling.
In conclusion, this project sets a benchmark for leveraging
AI
in
academic
advising.
By
combining
LLMs
and
Knowledge Graphs, the chatbot delivers a scalable and
personalized solution that redefines traditional advising meth-
ods. As institutions adopt AI-driven systems, this work lays
the groundwork for future innovations in education and
administrative functions.
REFERENCES
[1] B. S. Ghazala and K. S. Ibrahim, ”Bilingual AI-driven chatbot for aca-
demic advising,” *International Journal of Advanced Computer Science
and Applications*, vol. 13, no. 8, pp. 356–362, 2022.
[2] H. Truong, Q. Nguyen, and M. Le, ”Development of an AI chatbot to
support admissions and career guidance for universities,” *International
Journal of Emerging Multidisciplinary Fluid Sciences*, vol. 13, no. 2,
pp. 13–20, 2020.
[3] T. Teubner, J. Flath, and K. Hoffmann, ”Welcome to the era of ChatGPT
et al.: The prospects of large language models,” Business & Information
Systems Engineering, vol. 65, 2023.
[4] R. Aguila, S. Kumar, and L. Wang, ”Fine-tuning Llama 2 for scalable
academic advising,” *Journal of AI Research*, vol. 18, no. 2, pp. 34–49,
2024.
[5] M. A. Kuhail, N. Alkhateeb, and A. Alzaghari, ”Interacting with a
chatbot-based advising system: Understanding the effect of chatbot
personality and user gender on behavior,” *Informatics*, vol. 9, no. 4,
pp. 81, 2022.
[6] P. Oliveira and P. Matos, ”Introducing a chatbot to the web portal of
a higher education institution to enhance student interaction,” *ASEC*,
2023.
[7] Q. Zhang, H. Liu, and Y. Sun, ”Artificial intelligence in recommender
systems,” *Complex Intelligent Systems*, vol. 7, pp. 439–457, 2021.
[8] A. Kumar, R. Patel, and S. Gupta, ”Enhancing scalability in academic
advising systems using Spark,” *Proceedings of the Big Data Confer-
ence*, 2023.
[9] L. Labadze, M. Grigolia, and L. Machaidze, ”Role of AI chatbots
in education: Systematic literature review,” *International Journal of
Educational Technology in Higher Education*, vol. 20, p. 56, 2023.

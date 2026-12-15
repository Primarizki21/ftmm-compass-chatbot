---
title: "Using GPT and authentic contextual recognition to generate math word problems with difficulty levels"
source_file: "Publication 1_Ika Qutsiati Utami.pdf"
pages: 29
author: "Wu-Yuin Hwang "
extraction_engine: "PyMuPDF (fitz) + Tesseract OCR Fallback"
---

# Using GPT and authentic contextual recognition to generate math word problems with difficulty levels

## Executive Metadata & Abstract
- **File Source**: `Publication 1_Ika Qutsiati Utami.pdf`
- **Total Pages**: 29
- **Author(s)**: Wu-Yuin Hwang 

### Abstract
Automatic generation of math word problems (MWPs) is a challenging task in Natural Language Processing (NLP), particularly connecting it to real-life prob- lems because it can benefit students in developing a higher level of mathematical thinking. However, most of the MWPs are presented within a scholastic setting in a decontextualized way. This paper describes a prototype system that generates authentic math word problems (i.e., real-life problems) using authentic contextual recognition with controlled difficulty levels. Our innovative approach includes the acquisition of authentic contextual information through recognition technology, an instructional-based prompt generator for three different difficulty levels, and ques- tion generation through the Generative Pre-trained Transformer (GPT) model. We evaluated the performance of the system in terms of the quality of generated ques- tions using automatic evaluation and human evaluation. Further, we assessed the usability of the system using heuristic evaluation. The automatic evaluation showed our generated MWPs were relevant for geometry topics and varied in sentence gen- eration. The human evaluation found our system generated more realistic problems with satisfactory language quality and mathematical validity. Our system also pro- duced more questions with higher difficulty levels based on human evaluation. Heu- ristic evaluation captured the usability of the system and highlighted the potential to be applied in a pedagogical context for mathematics learning.

## Structural Content (Page-by-Page Extraction)

<!-- Page 1 -->
Vol.:(0123456789)
Education and Information Technologies
https://doi.org/10.1007/s10639-024-12537-x
1 3
Using GPT and authentic contextual recognition 
to generate math word problems with difficulty levels
Wu‑Yuin Hwang1,3 · Ika Qutsiati Utami1,2 
Received: 4 September 2023 / Accepted: 2 February 2024 
© The Author(s), under exclusive licence to Springer Science+Business Media, LLC, part of Springer Nature 
2024
Abstract
Automatic generation of math word problems (MWPs) is a challenging task in 
Natural Language Processing (NLP), particularly connecting it to real-life prob-
lems because it can benefit students in developing a higher level of mathematical 
thinking. However, most of the MWPs are presented within a scholastic setting 
in a decontextualized way. This paper describes a prototype system that generates 
authentic math word problems (i.e., real-life problems) using authentic contextual 
recognition with controlled difficulty levels. Our innovative approach includes the 
acquisition of authentic contextual information through recognition technology, an 
instructional-based prompt generator for three different difficulty levels, and ques-
tion generation through the Generative Pre-trained Transformer (GPT) model. We 
evaluated the performance of the system in terms of the quality of generated ques-
tions using automatic evaluation and human evaluation. Further, we assessed the 
usability of the system using heuristic evaluation. The automatic evaluation showed 
our generated MWPs were relevant for geometry topics and varied in sentence gen-
eration. The human evaluation found our system generated more realistic problems 
with satisfactory language quality and mathematical validity. Our system also pro-
duced more questions with higher difficulty levels based on human evaluation. Heu-
ristic evaluation captured the usability of the system and highlighted the potential to 
be applied in a pedagogical context for mathematics learning.
Keywords  Question generation · Math word problems · Authentic context · 
Difficulty level · Natural language processing · Primary school · Technology 
education
1  Introduction
Mathematical word problems (MWPs) refer to word problems from which the infor-
mation that is presented in the problem needs to be integrated into a mathemati-
cal formula, to solve the problem (Boonen et al., 2013). For teaching and learning 
Extended author information available on the last page of the article

---

<!-- Page 2 -->
Education and Information Technologies
1 3
purposes, MWPs have long been considered an important part of mathematic assess-
ment. It covers the heuristic and metacognitive skills in solving complex problems 
and using mathematics concepts in dealing with daily situations (Vicente et  al., 
2022). In addition, MWPs were considered a critical medium for transferring math-
ematical skills to everyday situations and a crucial skill for mastering general prob-
lem-solving (Fitzpatrick et  al., 2020). The conclusion derived from the extensive 
research on MWPs explained that MWPs require not only children’s mathematical 
knowledge but also their overall cognitive abilities, including the capability to con-
centrate on pertinent information in the problem statements, retain relevant informa-
tion about the problem situation in working memory, retrieve potential solution strat-
egies from long-term memory, and utilize their reading skills (Campos et al., 2013; 
Jitendra & Star, 2012; Swanson et al., 2019). Furthermore, according to the research 
conducted by Jitendra and Star (2012), there was a positive correlation between chil-
dren’s proficiency in MWPs and their understanding of mathematical concepts and 
computational skills. Solving word or story problems requires an individual’s ability 
to grasp the contextual information outlined in the problem, maintain awareness of 
the information provided, incorporate numerical values into the relational storyline 
structure, and carry out mathematical calculations (Novak & Tassell, 2017; Swan-
son et al., 2013).
Despite frequent exposure to the importance of MWPs for children’s mathematic 
and cognitive skills, creating handcrafted MWPs can be a time-consuming and dif-
ficult process (Zhang et al., 2018a, b). The generation of good MWPs by human 
evaluators to be included in mathematics learning for assessment instruments is an 
expensive and effortful process (Williams, 2011). For example, in elementary edu-
cation, teachers are required to create a substantial quantity of MWPs for students’ 
daily homework and regular tests. (Das et al., 2022). In this situation, the presence 
of automatic generation of MWPs can aid teachers in their work and alleviate their 
workload. On the other hand, the availability of MWPs from online forums and 
manually crafted templates is limited (Khodeir et al., 2018). In this context, it is 
considered highly important to automate the process of MWP generation in math-
ematics education. However, the automatic generation of MWPs represents a big 
challenge within the realms of NLP and educational technology (Liyanage & Ranat-
hunga, 2020; Sagara & Hagiwara, 2014; Wu et al., 2022). The creation of MWPs 
involves several processes that extend beyond basic computation, including han-
dling linguistic aspects to incorporate relevant information and constructing suitable 
mathematical problem statements (Wang et al., 2021).
In recent times, with the advancement of NLP techniques and computational pro-
cesses, several automated or semi-automated approaches have been documented in 
the literature for generating MWPs (Kurdi et al., 2020; Ughade & Kumbhar, 2020). 
However, existing MWP generation systems generally lack a "context," which refers 
to the real-world scenario in which the math equation is situated and is expressed 
within the text of the question (Fitzpatrick et al., 2020). MWPs can vary along the 
‘authenticity’ continuum with geometry word problems (Yip et al., 2020). It means 
that most of the MWPs used in educational practices are presented within a scho-
lastic setting in a decontextualized way. While, authentic problems (i.e., real-life 
problems) that can be solved using mathematics are on the high end concerning 
banyak MWPs di bidang pendidikan saat ini masih belum 
merepresentasikan kejadian nyata atau decontextualized

---

<!-- Page 3 -->
1 3
Education and Information Technologies	
students’ academic abilities (Verschaffel et al., 2020). Research has made a distinc-
tion between MWPs that involve the utilization of real-world knowledge for their 
solution (referred to as realistic MWPs) and the majority of problems encoun-
tered by students in school that do not require consideration of real-world informa-
tion (Verschaffel et al., 2020). Nevertheless, there is a scarcity of research that has 
taken authentic information i.e., real-world information into account in the auto-
matic generation of MWPs which might imply the nature of realistic responses to 
the problems (Fitzpatrick et al., 2019). Furthermore, the methods are also not clear 
for extracting or representing contextual information in the process of generating 
MWPs (Fitzpatrick et al., 2020).
Another challenging task of the generation of MWPs besides their authenticity is 
the control of MWP’s difficulty levels including basic level, intermediate level, and 
advanced level (Pakarinen & Kikas, 2019; Verschaffel et al., 2020). Several stud-
ies underscored the importance of generating different categories of MWPs, each 
requiring distinct levels of difficulty and problem-solving strategies for their repre-
sentation and resolution (Fuchs et al., 2011; Polozov et al., 2015; Rembert et al., 
2019). In the same vein, the theoretical framework underlined the link between 
different kinds of word problems with a general achievement level in mathematics 
(Swanson et al., 2019). This idea aligns with the principles of the variation theory of 
learning (Kullberg et al., 2017). According to the theory, learners need to encoun-
ter diverse problem types to discern and concentrate on the fundamental aspects of 
problem-solving. This skill enables students to refrain from relying on superficial 
cues (e.g., keyword strategy) as a general approach to solving any type of MWP. 
The semantic-mathematical structure of the problem has been considered to signifi-
cantly influence the level of difficulty (Vicente et al., 2022). It is noted that even 
problems that require only one-step addition or subtraction involve different seman-
tic-mathematical structures. The difficulty level of MWPs permits the students to 
adjust their ability to different kinds of problems and present responses in their own 
possible words (Swanson et al., 2019). It enables students with low to intermediate 
levels of math achievement to concentrate on solving the most straightforward word 
problems. However, individuals with high or advanced math achievement levels can 
tackle problems that demand profound conceptual understanding and/or heuristic or 
metacognitive thinking. The difficulty level is also considered a key aspect that dif-
ferentiates successful word problem-solving because it concerns different students’ 
ability to construct an accurate mental representation of the problem text (Boonen 
et al., 2016).
In this paper, we have proposed a novel approach for the automatic generation 
of MWPs for geometry. The system includes 3 modules: authentic context recogni-
tion and information acquisition, instructional-based prompt generator for GPT, and 
MWP generation. Compared to the previous studies, the present study describes an 
improved question generation system using authentic contextual information recog-
nition to create more realistic problems for geometry topics with controlled diffi-
culty levels including easy, intermediate, and advanced levels. Research on realistic 
word problems shows that incorporating real-world knowledge into MWP genera-
tion is a necessary task to develop realistic thinking and reasoning (Fitzpatrick et al., 
2020). The proposed system contributes to the literature in two following ways:

---

<!-- Page 4 -->
Education and Information Technologies
1 3
1.	 System design. An automatic system is proposed to generate geometry MWPs 
based on authentic contextual information using object recognition technology 
i.e., TensorFlow, object measurement using ARCore, and generative AI based on 
the GPT 3.5 language model which is helpful to facilitate geometry learning in 
an authentic context and provide a medium for mathematic assessment. Context 
acquisition is used to collect real-world or authentic information such as geom-
etry objects, shapes, and the properties values in surrounding areas (Lauer et al., 
2021). In this light, the problems generated are more contextual and realistic 
which can enable the connection of learning and daily life problems. In addition, 
we designed three different difficulty levels of MWPs including easy level, inter-
mediate level, and advanced level based on authentic contextual information as 
an input and the geometry curriculum.
2.	 System evaluation. We conducted an experiment using automatic evaluation and 
human evaluation to assess the quality of the proposed system concerning the 
question generation techniques. In addition, we also assessed the quality of the 
system using heuristic evaluation.
In the development of the MWP generation system, evaluation is a crucial step in 
understanding how well it performs question generation tasks and identifying ele-
ments that could be improved. Evaluation can also have the effect of influencing 
system development, as results deemed successful by a given evaluation methodol-
ogy can naturally steer research in that direction. The goal of this study is to show 
that the proposed system obtains good performance through automatic evaluation, 
human evaluation, and heuristic evaluation. Besides system performances, we also 
would like to demonstrate the reliability between automatic evaluation and human 
evaluation using Pearson correlation analysis. Hence, these give rise to our four pro-
posed research questions relating to evaluation tasks:
1.	 What are the results of the automatic evaluation of MWP generation from authen-
tic contextual recognition in terms of relevancy, diversity, and quality of sentence 
generation?
2.	 What are the results of the human evaluation of MWP generation from authentic 
contextual recognition performed by the teachers in terms of language quality 
and mathematical validity?
3.	 Is there any significant correlation between automatic evaluation and human 
evaluation?
4.	 What are the results of the heuristic evaluation performed by the teachers?
2  Related work
The automatic generation of MWPs is a novel task in Natural Language Generation 
(NLG) studies (Bandyopadhyay et al., 2017). MWPs are generally presented in natu-
ral language as problems about commonly encountered objects (Sundaram & Khem-
ani 2015). Some MWPs usually have a corresponding underlying math equation that

---

<!-- Page 5 -->
1 3
Education and Information Technologies	
students will need to identify by parsing the problem and then solving the problem 
using this equation (Zhang et al., 2019). They are commonly used in elementary and 
secondary math education for problem-solving and subjective assessment. Accord-
ing to the domain knowledge involved, MWPs can be categorized into five types 
(Wong et al., 2007). They are arithmetic word problems, geometry word problems, 
time word problems, velocity word problems, and algebra word problems. We pre-
sent an example for each type of MWP in Table 1. Compared to arithmetic, time, 
algebra, and velocity problems, geometry word problems is more complicated since 
it covers spatial and logical thinking (Yang et al., 2017). Geometry word problems 
requires more domain knowledge than other domains. Moreover, the generation of 
MWP for geometry involves two- or three-dimensional formulas each of which can 
constitute an area, perimeter, volume, or surface area.
To pursue the urge of modern ICT-based education, several automatic word prob-
lem generation models and systems are studied in the literature to make the math-
ematics teaching–learning process more effective (Cao et al., 2020; Liu et al., 2021; 
Pacheco-Venegas et al., 2015; Prasetyanto et al., 2020; Shi et al., 2015). A systematic 
literature review on automatic question generation (AQG) for educational purposes 
was conducted in 2020 (Kurdi et al., 2020). There are only five studies reported that 
have dealt with MWPs. One study focused on AQG across formal domains accord-
ing to a user-defined difficulty level (Singhal et al., 2016). Another study focused on 
general MWPs by developing a system that automatically generates MWPs using 
concepts from other subjects in a given curriculum (Gupta et al., 2017). A study 
by Polozov et al. (2015) proposed MWPs that are generated from general specifica-
tions using answer-set programming. Other studies focused on generating MWPs 
from equations and controlled parameters (Khodeir et al., 2018;  Wang & Su, 2016). 
We also reviewed other related studies published after 2019 that were not covered 
by Kurdi et al. (2020). A study proposed a new model called MWPGen that can 
automatically generate MWPs (Wu et  al., 2022). The system has a topic-expres-
sion co-attention mechanism to extract relevant information between topic words 
and expressions. This study generated MWPs based on several topic words and a 
math expression as input. The second related study proposed a novel neural network 
model to generate MWPs from the given equations and topics (Zhou et al., n.d). 
Automatic evaluation results showed that the model significantly outperforms the 
Table 1   Category of MWP in mathematics with example
Domain knowledge
Example
Arithmetic
Leonor had $5.00, then spent $2.00. How much does she have now?
Time
Lina traveled from Keelung to Taitung by train for six hours. When will she arrive 
in Taitung when she leaves Keelung at 9 AM?
Velocity
A car is moving at a rate of 55 miles per hour. If it travels for 3.5 h, how far does 
the car travel during that time?
Algebra
The sum of seven consecutive prime numbers is 58. What are the numbers?
Geometry
A parallelogram-shaped playground has a base length of 25 m and a height of 
12 m. What is its area?

---

<!-- Page 6 -->
Education and Information Technologies
1 3
baseline models. In human evaluations, the math word problems generated by the 
model are rated as being more relevant (in terms of solvability of the given equa-
tions and relevance to topics) and natural (i.e., grammaticality, fluency) than the 
baseline models. Another related study was conducted by Cao et al. (2021). Their 
target is to design a model to generate math problem text from the given equations 
and the generated math problem could be solved by the equations. Table 2 summa-
rizes the findings of all related studies.
From the existing literature, we have found that the proposed model or system 
mainly focused on generating MWPs with given equations and topics without incor-
porating visual representation to the body of MWPs and authentic contextual infor-
mation from learners’ daily life situations to make more authentic and realistic prob-
lems. In addition, we have observed that the majority of the methods focused on 
generating arithmetic-related problems instead of geometry word problems. Some 
of them also did not provide control over the difficulty levels of the problems. In this 
study, we have taken advantage of generative AI based on the GPT model to pro-
duce outputs (i.e., MWPs for geometry) in the same medium in which it is prompted 
(i.e., text-to-text). We focus on incorporating authentic contextual information into 
the body of MWPs to generate more realistic and authentic problems with controlled 
difficulty levels. Furthermore, we conducted an experiment using automatic evalua-
tion and human evaluation with 200 testing sets to measure the quality of the ques-
tion-generation technique.
3  Proposed system
Our proposed system is developed for mobile phones using the Android operating 
system. The system attempts to generate Geometry Word Problem (GWP) with three 
different difficulty levels from authentic contextual information. It may be help-
ful to automate the mathematic assessment in authentic learning settings. The pro-
posed system is subdivided into three modules: (1) authentic context recognition and 
information acquisition, (2) instructional-based prompt generation for GPT, and (3) 
MWP generation. To generate the MWP for geometry automatically, first, we have 
fetched the meaningful authentic context information as input, then they are fed into 
the prompt generator. The generator we designed is used to form an instructional-
based prompt for the chat-GPT tool for generating MWP automatically. Three prompt 
generators are designed to control three different difficulty levels of MWP i.e., easy 
level, intermediate level, and advanced level. Figure 1 shows the block diagram of the 
MWP generation process and Fig. 2 shows the overall system development process.
3.1  Authentic context recognition and information acquisition
Context is referred to as any information that can be used to characterize the situ-
ation of an entity where an entity can be a person, place, and a physical or compu-
tational object (Yang, 2006). Our system provides functionalities to help learners 
obtain geometrical objects in their surrounding area and enable authentic contextual

---

<!-- Page 7 -->
1 3
Education and Information Technologies	
Table 2   Summary of related works
Reference
Input
Topic
Language Difficulty Evaluation
Num. of 
evaluated 
question
Num. of participant
Polozov et al. (2015)
Requirement, ontology, and 
verbalization templates
Formal domain English
No
Crowdsourcing review; comparison 
with human-authored questions
25
1000 co-workers
Wang & Su (2016)
Not clear
Algebra
English
Yes
Student review
24
30 students
Gupta et al. (2017)
Text question
Arithmetic
English
No
Student review
8
12 students
Khodeir et al., (2018)
Not clear
Arithmetic
English
Yes
Expert review; student review; 
comparison with human-authored 
questions
25
4 experts
Zhou and Huang (2019) Equations and topics
Algebra
English
No
Automatic evaluation; human 
evaluation
50
3 experts
Cao et al. (2021)
Equations
Arithmetic
English
No
Automatic evaluation; human 
evaluation
50
3 experts
Wu et al. (2022)
Topic words and expressions Arithmetic
English
No
Automatic evaluation; human 
evaluation
100
3 experts

---

<!-- Page 8 -->
Education and Information Technologies
1 3
information acquisition. Our approach uses a camera function with an object detec-
tion model by TensorFlow Lite APIs for context acquisition. Single object prediction 
by TensorFlow Lite is implemented into our system to obtain the label that mostly 
represents the object. When an object is subsequently provided to the model by real-
time tracking, it will output a label of the object it detects and the score that indi-
cates the confidence that the detection was correct. Besides, we also employ the AR 
Core library for the Augmented Reality (AR) platform to provide a powerful func-
tion for measuring the distance between multiple points in a real environment. In our 
case, we used AR Core to measure the distance between two points that represent 
Fig. 1   Block diagram of MWP generation

---

<!-- Page 9 -->
1 3
Education and Information Technologies	
the properties of geometrical objects such as the length, the width, the diameter, 
the side, etc. In the context of mathematics learning, many researchers argue that 
most students are often not able to build a connection between the objects in two-
dimensional (2D) space, with that of a real-life 3D world, which as a result becomes 
difficult for students to distinguish geometric solids from flat shapes (Al-Ansi et al., 
2023). Technologies like AR are capable of providing solutions to the above-men-
tioned problem. AR technologies have revolutionized learning approaches through 
immersive digital experiences, interactive environments, simulation, and engage-
ment (Lin et al., 2022). Furthermore, for obtaining other contextual information, we 
used user-generated context using a form-filling function or manual input, for exam-
ple, the target of the problem and the characteristic of the object (i.e., stacked or 
unstacked). Authentic context recognition and information acquisition using mobile 
visual recognition are presented in Fig. 3. In addition, Fig. 4 shows object informa-
tion acquisition through manual input and Fig. 5 shows object measurement through 
ARCore.
3.2  Instructional‑based prompt generation with different difficulty levels
In this study, we used the Chat-GPT tool based on the GPT-3.5 language model with 
175 billion parameters to generate MWPs. To adapt the model into a downstream 
task i.e., a question generation task, instead of doing fine-tuning with updating the 
parameters in the underlying model, we leverage natural-language prompts and task 
demonstration as a context. The prompt is a text inserted as an input example to 
the language model to generate human-like text in response to prompts given to it 
(Moore et al., 2022). In the MWPs generation task, we design a function for gener-
ating instructional-based prompts according to the user’s input in contextual infor-
mation acquisition. Before creating the template for the prompts, we tested several 
Fig. 2   System development process

---

<!-- Page 10 -->
Education and Information Technologies
1 3
premises of the instructional-based prompt for Chat-GPT to obtain better-quality 
MWPs. Many versions of the prompt are generated by the prompt generator since 
our system covers the generation of MWP for different geometry objects both 2D 
and 3D (i.e., rectangle, square, triangle, parallelogram, trapezoid, circle, cube, and 
cuboid) with different difficulty levels (i.e., easy, intermediate, advanced). For a 
2D object, the problem is related to the perimeter and area of the object. Whereas, 
volume and surface area are the problems for 3D geometry objects. In designing 
difficulty levels, we referred to the geometry curriculum for elementary schools by 
The Ministry of Education (MOE) of Indonesia. Geometry is one of the longest-
established branches of mathematics with stable entities and the knowledge struc-
ture of geometry can be learned by referring to its curriculum (Hwang et al., 2020, 
2023). Simple problems of geometry focus on the basic calculation of two-dimen-
sional objects such as area and perimeter. Whereas, more complex problems involve 
Fig. 3   Authentic context recognition and information acquisition using mobile visual recognition

---

<!-- Page 11 -->
1 3
Education and Information Technologies	
higher mathematical reasoning related to object comparison and compound shape 
problems.
3.3  Question generation by GPT
The question generation module is performed by the Chat-GPT tool which is 
trained to follow an instruction in a prompt and provide an expected response. 
Fig. 4   Object information acquisition through manual input after authentic context recognition
Fig. 5   Object measurement through ARCore

---

<!-- Page 12 -->
Education and Information Technologies
1 3
Chat-GPT by Open AI is sensitive to input phrasing, so in this study, we attempt 
to provide non-ambiguous instructional prompts. We also performed several 
iterations for the process of selecting the optimal prompt for Chat-GPT to help 
the model compose better responses and better language quality of MWPs. For 
system implementation, there are four different development environments to 
be handled in building a successful MWP generation system i.e., front-end side, 
server-side, back-end side, and database side. First, we developed a front-end app 
using an Android application where students or instructors as users can interact 
with the system directly. The front-end side consists of the application features, 
appearance, behavior, and content of everything that appears on mobile apps. The 
main languages used for frontend development are Java for logical parts and XML 
for building user interfaces. In the second step, we build a Representational State 
Transfer Application Programming Interface (REST API) to serve all requests by 
application clients (i.e., Android Apps). The third process is about the incorpora-
tion of Chat-GPT API with the GPT-3.5 model on the cloud server. We used Vir-
tual Private Server (VPS) to host a web service that can be queried to obtain the 
response for MWPs. The Chat-GPT API based on the GPT-3.5 language model 
can be easily made available to other applications through API requests with an 
internet connection. In the last step, we stored the final generated question in the 
MySQL database. Figure 6 shows MWP generation results.
Fig. 6   MWPs generation for three difficulty levels (easy, intermediate, and advanced)

---

<!-- Page 13 -->
1 3
Education and Information Technologies	
4  Methodology
In this section, we discuss the methodology used to measure the effectiveness of the 
proposed MWP generation using automatic evaluation metrics (i.e., Semantic Tex-
tual Similarity (STS) and Bilingual Evaluation Understudy (BLEU) score which is 
n-gram based) and human evaluation performed by the teachers. In addition, we also 
conduct a heuristic evaluation using multiple criteria covering the evaluation of the 
usability aspect and pedagogical aspects of the system.
4.1  Procedure
To examine the proposed system, we recruited ten teachers to use the system and 
generate MWPs in an authentic context. They are asked to generate MWPs with 
three different difficulty levels (i.e., easy, intermediate, and advanced). Before their 
participation, we informed the participants about the research purpose, procedure, 
and confidentiality. We received their approval by obtaining a written document of 
informed consent. In total, we have collected 200 GWPs produced by our proposed 
MWP generation system as a testing set. Then, this dataset is evaluated in terms of 
its quality using automatic evaluation and human evaluation. Automatic evaluation 
is conducted by computing the STS score and BLEU-4 score. Whereas, the human 
evaluation is conducted by asking the teachers to score the 200-testing set based on 
the criteria presented in Table 4. In the final step, they evaluated the usability of the 
system using heuristic evaluation. Figure 7 illustrates the evaluation framework used 
in this study.
4.2  Evaluation metrics
4.2.1  Semantic textual similarity (STS)
STS is a metric that uses a set of documents or sentences to measure the distance 
(Yang et al., 2021). It is the task of evaluating how similar two texts are in terms 
Fig. 7   The evaluation framework

---

<!-- Page 14 -->
Education and Information Technologies
1 3
of their meaning. The method uses the likeness of their meaning or semantic con-
tent in contrast with string similarity, which calculates their syntactical represen-
tation (Farouk, 2019). Semantic similarity is estimated by topological similarity 
using an ontology that calculates the distance between terms or concepts (De Boni 
& Manandhar, 2003). Semantic relatedness between words or sentences is calcu-
lated using statistical measures such as a vector space model. The objective of the 
STS tasks is to predict the similarity between a given instructional-based prompt 
and generated MWPs. The better one will have a higher semantic similarity score 
indicating the relevancy of the given input i.e., instructional-based prompt, and gen-
erated output i.e., generated MWPs (Mazidi & Nielsen, 2014). In addition, we also 
calculated the average STS score for every single generated question compared to all 
generated questions. The objective is to measure the diversity of generated sentences 
or language generation in composing the questions. The better one will have a lower 
semantic similarity score indicating the diversified questions generation. STS value 
ranges from 0 to 1, where 0 indicates no identical meaning between two texts, and 
value 1 indicates the highest similarity score in terms of the meaning (Luo et al., 
2021). The values 0.6 and 0.8 indicate moderate and strong semantic similarity, 
respectively.
4.2.2  Bilingual evaluation understudy (BLEU)
We evaluated the capability of the system in terms of generating relevant questions 
from authentic contextual information using the BLEU metric. It is based on the 
idea that the closer the predicted sentence is to the target sentence, the better the 
score is (Datta et al., 2022). This metric refers to the precision concept which meas-
ures the number of words in the predicted sentence that also occur in the target sen-
tence. BLEU is calculated based on n-grams which is a set of’n’ consecutive words 
in a sentence (Noorbehbahani & Kardan, 2011). The score is the geometric mean 
of the n-gram precisions. BLEU scores are between 0 and 1. A score of 0.6 or 0.7 
is considered the best for sentence generation and translation tasks, yet unrealistic 
in practice (Rodrigo & Peñas, 2017). Table 3 shows BLEU score interpretation for 
sentence generation tasks.
Table 3   BLEU score interpretation
BLEU Score
Interpretation
 < 1.0
The undesired outcome of question generation
1.0–1.9
Difficult to obtain the gist of question generation
2.0–2.9
The gist is clear, but question generation has significant 
grammatical errors
3.0–4.0
Understandable to good question generation
4.0–5.0
High-quality question generation
5.0–6.0
Very high quality, adequate, and fluent question generation
 > 6.0
Question generation quality is often better than human

---

<!-- Page 15 -->
1 3
Education and Information Technologies	
4.2.3  Human evaluation
For manual scoring, 10 different teachers having mathematics education expertise 
and more than five years of teaching experience were given translated versions of 
the generated math word problems to assign their scores. Each question is evalu-
ated using multiple criteria having scales ranging from 0 to 10. After generating the 
questions using the system, they are asked to mark the quality of the generated ques-
tion using some criteria presented in Table 4.
4.2.4  Heuristic evaluation
Heuristic evaluation is an expert analysis that involves a comprehensive examination 
of the system to assess its adherence to usability and design principles, as well as 
its alignment with project objectives (Pacheco-Venegas et al., 2015). Our proposed 
system was subjected to a heuristic evaluation conducted by a panel of ten teachers 
as evaluators. They have expertise in learning design and mathematics education. 
All evaluators utilized and analyzed the system to assess various aspects of usability 
and instructional design. The evaluators explored the system freely, performing vari-
ous tasks related to question generation with different difficulty levels. In the end, 
each evaluator shared their perspectives on various aspects of usability including the 
functionality, the pedagogical aspect, and technical design. Following the heuristic 
evaluation, each of the ten evaluators provided a report containing their respective 
comments and suggestions regarding the performance of the system. Certain issues 
highlighted by the evaluators were promptly addressed and resolved. Overall feed-
back and suggestions regarding enhancements to various aspects of the system were 
documented and thoroughly analyzed. Moreover, specific aspects identified as weak-
nesses were enhanced and improved.
5  Result and discussion
5.1  Automatic evaluation
In the automatic evaluation in Table 5, we employed STS metrics by the Hugging 
Face model and the BLEU-4 metrics for evaluating 200 system-generated questions. 
First, the STS metric is used to measure the relevancy of the output toward the input 
by computing the semantic similarity score between the generated MWPs and the 
instructional-based prompts. Second, the STS metric was applied to measure the 
diversity of the output by computing the similarity of each generated MWP toward 
all generated MWPs. In addition, we calculated the BLEU-4 score for assessing 
question generation quality.
The results of automatic evaluation can be found in Table  5. The results 
showed that a total of 200 system-generated MWPs achieved an average relevancy 
score of 0.818 out of 1.0 indicating high semantic relevance concerning designed 
instructional prompts. It means that the generated MWPs are semantically related 
to the authentic contextual information as the given input. It also showed that the

---

<!-- Page 16 -->
Education and Information Technologies
1 3
Table 4   Human evaluation criteria
Category
Criteria
Reference
Description
Linguistic aspect
Relevancy
(Horbach et al., 2020)
Measures whether a problem has relevant content words, named entities, and ques-
tion types to address the relevancy of questions
Language fluency
(Horbach et al., 2020)
Measured if the generated question looks grammatically correct
Language comprehensibility
(Steuer et al., 2021)
Measured if the generated question easily can be understandable
Linguistic complexity
(Steuer et al., 2021)
Measured if the generated question easily and simply communicates and describes 
the features of linguistic production (question)
Completeness
(Horbach et al., 2020)
Measures whether a problem has a clear question clause and provides enough 
information to solve the question
Mathematical aspect
Answerability
(Steuer et al., 2021)
Measured in terms of solvability and number of corrections required to make the 
question
Mathematical applicability
(Horbach et al., 2020)
To testify the mathematic equation or formula applicable to solve the question
Difficulty level
(Singhal et al., 2016)
Measured the difficulty level of generated questions
Realistic level
(Fitzpatrick et al., 2020)
Measured the relatedness of generated questions to daily life problems

---

<!-- Page 17 -->
1 3
Education and Information Technologies	
MWP generation system proposed in this study can be tailored to the specific 
task according to authentic contextual information acquisition. In NLG, questions 
with higher semantic relevance are considered easier to understand (Luo et al., 
2021). In addition, questions should be relevant to the input sentence and hence 
generate reasonable questions.
Furthermore, according to the STS testing among generated MWPs, the pro-
posed approach produced a lower similarity score (mean = 0.464), which demon-
strates a diversity or variation in sentence generation among 200 generated ques-
tions. It means our proposed system produced textual diversity in automatically 
generated questions. Most studies only consider the quality of generated questions 
and neglect their diversity (Das et al., 2022; Liu et al., 2017; Singhal et al., 2016). 
Whereas, the diversity aspect is an important and measurable dimension of qual-
ity in question generation tasks (Zhang et al., 2021). For pedagogical implication, 
establishing diversities of math questions can help students experience different 
problems that require different approaches, modeling, and techniques to solve. 
This situation can lead to better mathematical performance since they can solve 
problems using different methods.
In addition to the STS result for relevancy and diversity criteria, the mean 
value of the BLEU-4 score is 0.491, which is considered high in the range of 
0.4–0.5 (see Table 3), yielding good performance of the question generation task. 
The score demonstrates that the generated MWPs produced by our proposed sys-
tem are matched with reference information i.e., authentic contextual information. 
However, the BLEU metric focuses only on the surface forms of the questions 
and does not reflect their semantics. So, human evaluations are needed to confirm 
this result. Table 5 also shows that all generated questions with different difficulty 
levels, in general, achieve STS scores of more than 0.7 for relevancy and less than 
0.5 for diversity. Furthermore, BLEU scores were found in the range of 0.4–05 
for each difficulty level indicating good quality of question generation task.
In conclusion, with the aforementioned results, we concluded that our pro-
posed MWP generation system can produce a diverse and semantically relevant 
output with high-quality sentence generation.
Table 5   Automatic evaluation results for different difficulty levels of MWPs
Difficulty level
n
Statistic
Relevance Score
Diversity Score
BLEU-4 Score
Easy
130
Mean
0.836
0.465
0.503
Std. Dev
0.084
0.042
0.088
Intermediate
39
Mean
0.801
0.463
0.469
Std. Dev
0.052
0.047
0.054
Advanced
31
Mean
0.768
0.462
0.471
Std. Dev
0.071
0.045
0.046
Total
200
Mean
0.818
0.464
0.491
Std. Dev
0.080
0.043
0.079

---

<!-- Page 18 -->
Education and Information Technologies
1 3
5.2  Human evaluation
The 200 system-generated MWPs were evaluated by ten evaluators to assess their 
quality based on multiple criteria. The ten evaluators are teachers who have content 
knowledge in mathematics with multiple years of teaching experience. To evaluate 
the quality of MWPs, they used a 9-item rubric with 10 Likert scales that have been 
used in previous studies for assessing linguistic aspects and mathematical aspects 
of the questions (see Table 4). The inter-rater reliability was assessed via Cohen’s 
Kappa (κ = 0.85) on average, indicating a substantial level of agreement.
The result of the human evaluation is presented in Table 6. We found that most of 
the system-generated MWPs were rated relevant by human evaluators. The average 
rating for relevancy was found to be 9.30 for the easy level, 9.53 for the intermedi-
ate level, and 9.06 for the advanced level, which indicates that the proposed system 
can generate highly relevant MWPs to the corresponding contextual information. In 
other words, the prompt generator we designed allows the GPT model to proceed 
with the authentic contextual information as the input passage to generate more rel-
evant MWPs. It also indicates that the generated MWP has relevant content words, 
named entities, and question types to address the relevancy of questions.
The average score for language fluency and language comprehensibility for each 
difficulty level in this evaluation was 8.84 to 8.94 and 8.45 to 9.07, respectively. It 
indicates that there is no significant difference in linguistic scores for fluency and 
comprehensibility at various difficulty levels. It means that most of the generated 
MWPs were rated as understandable and free of grammatical errors.
However, there is a significant difference in linguistic scores for complexity. We 
can see in Table 6 that easy-level MWPs (mean = 3.90) have an average score lower 
than intermediate (mean = 6.89) and advanced-level MWPs (mean = 8.51). It means 
that easy-level MWPs easily and simply communicate and describe the features of 
linguistic production stated in the question sentence compared to intermediate and 
advanced-level MWPs. This result is necessary and important as the key idea of 
Table 6   Human evaluation result
Dimension
Sub-dimension
Cohen’s κ
Easy
(n = 130)
Intermedi-
ate (n = 39)
Advanced
(n = 31)
Mean
SD
Mean
SD
Mean
SD
Linguistic aspect
Relevancy
0.89
9.30
1.07
9.53
0.74
9.06
1.50
Language fluency
0.78
8.84
1.55
8.94
1.35
8.87
1.58
Language comprehensi-
bility
0.82
8.71
1.72
9.07
0.97
8.45
1.81
Linguistic complexity
0.91
3.90
1.82
6.89
1.78
8.51
1.43
Completeness
0.79
9.09
1.34
9.38
0.83
8.96
1.46
Mathematical aspect
Answerability
0.90
9.13
1.19
9.41
0.78
8.83
1.91
Mathematical applicability
0.86
9.20
1.30
9.46
0.84
8.77
1.75
Difficulty level
0.93
6.10
2.09
7.53
1.63
9.58
0.66
Realistic level
0.79
9.11
1.49
9.34
1.18
9.19
1.12

---

<!-- Page 19 -->
1 3
Education and Information Technologies	
our approach is to produce MWPs with different difficulty levels for students. Our 
approach is expected to become a valuable tool for instructional scaffolding in the 
mathematics domain, not only for assessment but also for data-driven research on 
the individual aspects of problem complexity. Note that different difficulty levels of 
questions can provide personalized pedagogy to support the different needs of teach-
ers and the different interests of students.
The evaluation result in the linguistic aspect for completeness also shows that 
most of the questions are rated clear in the question clause and provide enough con-
textual information to solve the problems. The average score for completeness was 
9.09 for the easy level, 9.38 for the intermediate level, and 8.96 for advanced-level 
MWPs. Completeness is an important property of question since it ensures the mes-
sage properly being conveyed. The completeness evaluation result indicates that our 
proposed system can generate MWP with the necessary information and details that 
are required to convey the intended meaning of the problem.
Furthermore, in terms of the mathematical aspect, the evaluation shows that most 
of the generated MWPs are rated as answerable by the expert evaluators. The aver-
age rating for answerability was found to be 9.13 for the easy level, 9.41 for the 
intermediate level, and 8.83 for the advanced level, which indicates the possibility 
that the generated MWPs can be answered by elementary school students from the 
context provided. For educational purposes, answerability encompasses an essential 
aspect of questions since it is an instrument to assess students’ understanding and 
knowledge construction.
Similar to this criterion, Table 6 also reports that different ways of mathematics 
are applied to solving the generated MWPs. The average score was found to be 9.20 
for the easy level, 9.46 for the intermediate level, and 8.77 for the advanced level. 
It means that mathematical equations or formulas are highly applicable to solving 
problems with different difficulty levels. However, the answerability and mathemati-
cal applicability of the generated MWPs highly rely on the context provided in the 
information acquisition. It means being able to generate more relevant context for 
additional inputs can greatly enhance the system performance in terms of generating 
answerable and solvable MWPs.
Moreover, most importantly, difficulty level validation by human evaluators is 
consistent with difficulty levels designed by the system. Advanced-level questions 
with a difficulty average score of 9.58 outperformed the difficulty rating score for 
intermediate level (mean = 7.53) and easy-level MWPs (mean = 6.10). However, 
the difficulty score for the easy level exceeds a moderate score of 5. Based on the 
interview result with the evaluators, this is because the generated MWPs for easy 
level produce a number with two decimal places in the question contexts. For exam-
ple, the property’s value for a rectangle can be the height with two decimal places 
as 0.84 m and length with two decimal places as 0.45. Our generated MWPs did 
not perform a rounding task to find the approximate value of a number in the ques-
tion context. So, easy-level questions result in decimal multiplication to solve the 
problems.
In the last evaluation item of the mathematical aspect, we would like to testify 
to the realistic level of generated MWPs. The result of human evaluation shows 
that all difficulty levels of MWPs were considered highly realistic with an average

---

<!-- Page 20 -->
Education and Information Technologies
1 3
score of 9.11 for the easy level, 9.34 for the intermediate level, and 9.19 for the 
advanced level. This finding indicates that our approach can generate more realis-
tic word problems by incorporating real-world knowledge into MWPs. Research 
suggests that having realistic knowledge of any type of word problem can improve 
children’s realistic thinking and might predict children’s ability in realistic respond-
ing (Fitzpatrick et al., 2020). Research also showed that in realistic MWPs, students 
have to evaluate the numerical response in the context of the situation described in 
the problem text and require realistic consideration to solve the problems (Verschaf-
fel et al., 2020). It means when improvements have been found at a realistic level of 
MWPs, at the same time, the realistic response of students will be also improved. A 
predominant finding in the body of realistic MWPs, also argued that those who can 
solve realistic word problems are especially good at constructing a situation model 
and re-evaluating their answer, which makes them especially good at solving word 
problems in general (Wong et al., 2007).
In summary, the human evaluation of the generated MWPs shows high linguistic 
quality and mathematical validity. This result also validates the proposed system as 
a useful tool to automatically generate MWP for mathematic assessment.
5.3  Correlation analysis between automatic evaluation and human evaluation
This study used the Pearson correlation analysis to measure the linear relationship 
between automatic evaluation and human evaluation. If a Pearson correlation coef-
ficient has an associated p-value below 0.05, then it can be considered statistically 
significant. The result of the Pearson correlation is presented in Table 7.
A positive linear relationship exists between relevancy by human evaluation and 
relevancy by automatic evaluation represented by the Pearson correlation coefficient 
0.214 and statistically significant at the α = 0.01 level. It implies that the quality of 
generated MWPs for relevancy criteria by the automatic evaluation result is consist-
ent with the relevancy evaluation by human evaluation. Relevancy by human evalu-
ation also positively correlated with diversity by automatic evaluation (r = 0.164), 
implying the more diverse the output (i.e., question generation), the more relevant 
the result is.
Table 7   Pearson correlation analysis between automatic evaluation and human evaluation
Note: *p < .05; **p < .01; HE1 = relevancy; HE2 = language fluency; HE3 = language comprehensibil-
ity; HE4 = linguistic complexity; HE5 = completeness; HE6 = answerability; HE7 = math applicability; 
HE8 = difficulty level; HE9 = realistic level; AE1 = relevancy; AE2 = sentence diversity; AE1 = BLEU 
score; AE4 = difficulty level designed by the system
Criteria
Human evaluation
HE1
HE2
HE3
HE4
HE5
HE6
HE7
HE8
HE9
Automatic evaluation
AE1
.214**
.039
.038
-.436**
.064
.079
.103
-.163*
.009
AE2
.164*
.009
.009
-.194**
.044
.052
.025
-.079
.013
AE3
.011
-.003
.013
-.517**
-.015
.012
.004
-.203**
-.060
AE4
-.026
.020
-.008
. 722**
.009
-.030
-.061
.554**
.042

---

<!-- Page 21 -->
1 3
Education and Information Technologies	
Furthermore, linguistic complexity by human evaluation is also significantly 
correlated with relevancy by automatic evaluation (r = -0.436). However, the rela-
tionship is negative, implying lower complexity in sentence generation will achieve 
higher semantic relevance. In addition, linguistic complexity also negatively corre-
lates with diversity (r = -0.194) and BLEU score (r = -0.517) at a significant level of 
0.01. It indicates the more likely the generated MWPs to easily and simply commu-
nicate and describe the features of linguistic production, therefore the more diverse 
and better quality of sentence generation will be obtained.
Moreover, we found the difficulty level by human evaluation negatively correlates 
with relevancy by automatic evaluation (r = -0.163) and BLEU score (r = -0.203). It 
showed that generated MWPs with lower difficulty levels will produce better seman-
tic relevance and better sentence generation scores. Most importantly, the difficulty 
level generated by the proposed system is positively correlated with difficulty level 
evaluation performed by human evaluation (r = 0.554). Hence, it confirms that the 
proposed system can produce various relevant MWPs with different difficulty levels 
for geometry learning.
In summary, the automatic evaluation achieved a high level of correlation with 
human evaluation scores in a particular metric. This result demonstrates the good 
performance of the system by taking into consideration both automatic evaluation 
and human evaluation. It also confirms that automatic evaluation result is supported 
by human evaluation results by demonstrating that a particular automatic evaluation 
metric correlates well with human judgments in a given domain.
5.4  Heuristic evaluation
Table 8 presents the quantitative feedback of the heuristic evaluation by the ten eval-
uators. We adopted the heuristic evaluation used by Sobrino-Duque et al. (2022).
Overall, the findings indicated that the proposed system for the automatic genera-
tion of MWPs matches real-world situations (mean = 4.54). It means users’ language 
including words, phrases, and concepts provided by the system is familiar to users 
and it makes information about the MWPs appear in a natural and logical order. 
They are also able to easily control the user interface and quickly correct mistakes on 
Table 8   Heuristic evaluation results
Heuristics
Criteria
Mean
Std. Dev
H1
Match between system and real-world
4.54
0.655
H2
User control and freedom
4.09
0.995
H3
Error prevention
4.09
0.668
H4
Aesthetic and minimalist design
4.72
0.616
H5
The efficiency of use and performance
4.18
1.113
H6
Usability
3.90
1.083
H7
Functionality
4.72
0.445
H8
Pedagogical aspect
4.90
0.287
H9
Technical design
4.54
0.655

---

<!-- Page 22 -->
Education and Information Technologies
1 3
choices made (mean = 4.09). Furthermore, the system provides appropriate sugges-
tions and notification messages while completing specific tasks so that the user can 
minimize the error (mean = 4.09). In terms of design interface, all evaluators agree 
that the system provided good design (mean = 4.72) following a standard design 
pattern and user interface principle such as providing clear color combinations for 
background or graphics and avoiding inconsistent color and font selection. The sys-
tem is also easy to use to meet teacher’s needs and increase their productivity, espe-
cially in providing appropriate MWPs with better performance (mean = 4.18).
However, item six for usability offered a cause for concern since its value 
(mean = 3.90) is lower compared to other items. Usability is a measure of how 
well a specific user in a specific context can use a system to achieve a defined goal 
effectively. Based on the interview results, teachers regarded that one function in 
measurement is prone to time spent since it has some limitations for example can-
not detect some objects with floating positions or vertically oriented. However, they 
were optimistic about the functionality provided by the system (mean = 4.72) since 
it is potential and useful for reducing their burden. From a pedagogical point of 
view, the proposed system is considered important because it produces good qual-
ity GWPs as a medium of assessment and in order to grow learners’ mathematical 
thinking and reasoning (mean = 4.90). Moreover, teachers found the technical design 
to be logical (mean = 4.54). The contents and pedagogical solutions are suitable for 
mathematics learning practice. Additionally, we have documented qualitative feed-
back from the evaluators including their comments and suggestions in Table 9 and 
Table 10.
In summary, taking together the quantitative and qualitative feedback, we can 
obtain valuable insights into how well the proposed system is designed and its 
potential to be used in a pedagogical context for facilitating mathematics learning.
6  Conclusion and future work
This paper proposed a novel approach for the MWPs generation task using genera-
tive AI with a GPT 3.5 model. There are three tasks in the automatic generation 
of MWPs proposed in this study i.e., the acquisition of authentic contextual infor-
mation through recognition technology, an instructional-based prompt generator for 
three different difficulty levels, and question generation through GPT. Recognition 
technology such as TensorFlow and AR-based measurement systems were used to 
acquire authentic contextual information for generating geometry word problems. In 
addition, we designed three different difficulty levels of MWPs (i.e., easy, intermedi-
ate, and advanced) based on authentic contextual information and geometry elemen-
tary school curriculum. The main findings of the system evaluation are as follows:
(1)	 Based on the automatic evaluation, results showed that the proposed system 
can generate relevant and diversified MWPs to the given authentic contextual 
information with high-quality sentence generation.
(2)	 Human evaluation highlighted that the proposed system generated more realistic 
problems with satisfactory language quality and mathematical validity. It also

---

<!-- Page 23 -->
1 3
Education and Information Technologies	
can produce more problems with higher difficulty levels based on human evalu-
ation.
(3)	 The automatic evaluation achieved a high level of correlation with human evalu-
ation scores implying that the quality of generated MWPs by the human evalu-
ation result is consistent with the automatic evaluation result.
(4)	 Additionally, heuristic evaluation captured the usability of the system and high-
lighted the potential to be applied in a pedagogical context for mathematics 
learning.
Table 9   Comments by the ten evaluators concerning heuristic criteria
Heuristics
Comment
H1
(1) Icons are familiar and the menu is ordered in logical ways with clear names and tasks
(2) The proposed system described the question generation tasks with familiar terminology
H2
(1) The navigation between pages is simple and visible
(2) It is not easy to control or select the object if the internet connection is not stable
(3) There is difficulty in measuring the floating object using the AR function
(4) When the app has locked an object, it will be difficult to move to another object
(5) Recognition technology is quite difficult to do especially for floating objects
H3
(1) The system can prevent errors from users by displaying informative pop-up messages
(2) It is difficult to measure the floating object, sometimes it comes out by itself without 
being touched
(3) It is difficult to measure the length of a large object
(4) Difficulty taking multiple pictures of objects vertically
H4
(1) The system uses a high-contrast color combination of font, graphics, and background to 
ensure readability
(2) The maximum number of colors in use is three
(3) The system provides a minimalist and material design that is suitable for educational 
purposes
(4) The user interface provides a home screen that helps users focus on specific functions
H5
(1) Features of the system are effective and successful in generating relevant MWP
(2) The system supports both novice and expert users
H6
(1) The system provides a user-friendly design
(2) The system is easy to use by the teachers
(3) The system is suitable for teachers and students for mathematics learning
H7
(1) The system did not support the old device version and the lower Android version
(2) Measurements with AR Core require objects that are textured and non-reflective, so 
surface detection for objects that are not in that characteristic will be difficult
(3) For floating objects, it is sometimes difficult to detect and know the size of the object
(4) There are still not many objects recognized in the object detection feature, but it’s not a 
serious problem because there is an object name editing feature on the system
(5) Network constraints happen so that when measuring objects using AR services, meas-
urement points do not appear
H8
(1) The system can produce diverse MWPs with good sentence quality
(2) The generated MWPs are suitable for assessing the mathematic skills of elementary 
school students
(3) The generated MWPs are relevant for geometry topics
H9
(1) Overall, the proposed system provided a good design in terms of technical part

---

<!-- Page 24 -->
Education and Information Technologies
1 3
As a practical implication of the findings, we suggest using the proposed MWP 
generation system for facilitating mathematic problem-solving activities for students 
in an authentic learning environment. As learning is taking place in diverse and rich 
environments, the incorporation of authentic contextual information and personal-
ized needs like difficulty level in the AQG system brings opportunities for students 
to develop situation models that are necessary for their mathematical modeling. Fur-
thermore, generating questions manually and searching for a question with a specific 
difficulty is likely to be tedious for exam designers. In this light, the automatic gen-
eration of MWPs with various difficulty levels can support teacher in reducing their 
work and provide personalization in mathematic learning practices.
We demonstrated the potential of integrating generative AI with the GPT 4 model 
that can generate text from images, more mature recognition technology, and AR 
technology to support the automatic generation of MWP as mathematic learning 
assessment materials. It can provide a novel approach to generating realistic MWP 
from an authentic context. However, this study has some limitations. Firstly, the 
human evaluation conducted by the evaluators with a small sample size (N = 10) 
Table 10   Suggestions by the ten evaluators concerning heuristic criteria
Heuristics
Suggestion
H1
(1) Provide bilingual options or translation features for users who are not familiar with 
English
(2) Use simple terminology for mathematical learning and avoid complex words
H2
(1) Improve object recognition using a better model that has more objects in the training
(2) Improvements in the object sizing feature to get closer to the actual size of the detected 
object
(3) Expansion of the object detection and measurement area
H3
(1) If used widely, the system should be compatible with older versions of Android
(2) Update the AR Core function to enable floating objects, large objects, and objects with 
smooth surfaces
H4
(1) Avoid more than four color combinations
(2) Avoid long scrolling on specific pages of the system
H5
(1) Need to conduct system testing to evaluate how the various components of the system 
interact together particularly while multiple users access the system at the same time
(2) Reduce the error, for example, by avoiding closing the system automatically whenever 
unsuccessfully measuring the floating objects
H6
(1) Conducting usability testing by employing students as participants in real teaching 
situations
(2) Add more criteria in usability evaluation for comprehensive assessment
H7
(1) Ensure the system can be used in different environments such as different versions of 
Android and mobile phones
(2) Ensure all the functions can work well in facilitating mathematic learning
H8
(1) The system can facilitate mathematic problem-solving activity in an authentic context. 
However, it needs improvement not only for generating the questions but also for 
responding to the problems
(2) Provide gamification features such as automatic quizzes for assessing student’s math-
ematical skills using the generated questions as the assessment materials
H9
(1) More tests are needed for technical design to ensure the system behaves as specified

---

<!-- Page 25 -->
1 3
Education and Information Technologies	
may affect the validity of the statistical analysis. Second, since the proposed sys-
tem enabled AR features supported by Google AR Core, it needs hardware and soft-
ware requirements for compatibility. Third, the system is also limited by the anchor 
that facilitates object disposition tracking in real-time. It means users need to virtu-
ally place a geometry object in their surroundings in a proper way before doing the 
measurement of its properties. Moreover, due to limited access to the related system 
with the same approach, we did not conduct a comparative analysis against the exist-
ing approach or state-of-the-art system to evaluate our system performance.
Furthermore, future work can expand the findings of this study by applying more 
NLP metrics such as the Bidirectional Encoder Representations from Transformers 
(BERT) Score to evaluate the sentence generation model. This metric may correlate 
better with human judgments and provides stronger model selection performance 
than existing metrics. Moreover, we will also consider comparative analysis and 
experimental activity using quasi-experiments involving elementary school students 
to investigate the impact of our system on their mathematic learning performances. 
It opens further opportunities for engaging students in the process of MWP gen-
eration and leveraging both human and language models to assist in the evaluation 
process.
Data availability  The data used to support the findings of this study are available at t.ly/K8vp3.
Declarations 
Conflict of interest  All authors declared that there are no conflicts of interest.
References
Al-Ansi, A. M., Jaboob, M., Garad, A., & Al-Ansi, A. (2023). Analyzing augmented reality (AR) and 
virtual reality (VR) recent development in education. Social Sciences & Humanities Open, 8(1), 
100532. https://​doi.​org/​10.​1016/j.​ssaho.​2023.​100532
Bandyopadhyay, S., Sharma, D. S., & Sangal, R. (2017). Natural Language Programming with Auto-
matic Code Generation towards Solving Addition-Subtraction Word Problems. In NLP Association 
of India. NLPAI. http://​docs.​oracle.​com/​javase/. Accessed 10 Sept 2023
Boonen, A. J., van der Schoot, M., van Wesel, F., de Vries, M. H., & Jolles, J. (2013). What underlies 
successful word problem solving? A path analysis in sixth grade students. Contemporary Educa-
tional Psychology, 38(3), 271–279. https://​doi.​org/​10.​1016/j.​cedps​ych.​2013.​05.​001 
Boonen, A. J., de Koning, B. B., Jolles, J., & van der Schoot, M. (2016). Word problem solving in con-
temporary math education: a plea for reading comprehension skills training. Frontiers in Psychol-
ogy, 7, 191. https://​doi.​org/​10.​3389/​fpsyg.​2016.​00191
Campos, I. S., Almeida, L. S., Ferreira, A. I., Martinez, L. F., & Ramalho, G. (2013). Cognitive processes 
and math performance: a study with children at third grade of basic education. European Journal of 
Psychology of Education, 28(2), 421–436. https://​doi.​org/​10.​1007/​s10212-​012-​0121-x
Cao, T., Zeng, S., Zhao, S., Mansur, M., & Chang, B. (2020). Generating Math Word Problems from 
Equations with Topic Controlling and Commonsense Enforcement. http://​arxiv.​org/​abs/​2012.​
07379. Accessed 10 Sept 2023
Cao, T., Zeng, S., Zhao, S., Mansur, M., & Chang, B. (2021). Generating math word problems from 
equations with topic consistency maintaining and commonsense enforcement. In I. Farkaš, P. 
Masulli, S. Otte, & S. Wermter (Eds.), Artificial neural networks and machine learning – ICANN

---

<!-- Page 26 -->
Education and Information Technologies
1 3
2021. ICANN 2021. Lecture notes in computer science (Vol. 12893). Springer. https://​doi.​org/​10.​
1007/​978-3-​030-​86365-4_6
Das, B., Majumder, M., Sekh, A. A., & Phadikar, S. (2022). Automatic question generation and answer 
assessment for subjective examination. Cognitive Systems Research, 72, 14–22. https://​doi.​org/​10.​
1016/j.​cogsys.​2021.​11.​002
Datta, G., Joshi, N., & Gupta, K. (2022). Analysis of automatic evaluation metric on low-resourced lan-
guage: BERTScore vs BLEU score. In S. R. M. Prasanna, A. Karpov, K. Samudravijaya, & S. S. 
Agrawal (Eds.), Speech and Computer. SPECOM 2022. Lecture Notes in Computer Science (Vol. 
13721). Cham: Springer. https://​doi.​org/​10.​1007/​978-3-​031-​20980-2_​14
De Boni, M., & Manandhar, S. (2003). The Use of Sentence Similarity as a Semantic Relevance Metric 
for Question Answering. www.​aaai.​org. Accessed 10 Sept 2023
Farouk, M. (2019). Measuring sentences similarity: a survey. Indian Journal of Science and Technology, 
12, 974–6846. https://​doi.​org/​10.​17485/​ijst/​2019/​v12i25/​143977
Fitzpatrick, C. L., Hallett, D., Morrissey, K. R., Yıldız, N. R., Wynes, R., & Ayesu, F. (2019). Response 
sentences, examples, and authenticity do not help children solve real wor(l)d problems. Learning 
and Instruction, 61, 111–125. https://​doi.​org/​10.​1016/j.​learn​instr​uc.​2018.​10.​002
Fitzpatrick, C. L., Hallett, D., Morrissey, K. R., Yıldız, N. R., Wynes, R., & Ayesu, F. (2020). The rela-
tion between academic abilities and performance in realistic word problems. Learning and Indi-
vidual Differences, 83, 101942. https://​doi.​org/​10.​1016/j.​lindif.​2020.​101942
Fuchs, L. S., Compton, D. L., Fuchs, D., Hollenbeck, K. N., Hamlett, C. L., & Seethaler, P. M. (2011). Two-
stage screening for math problem-solving difficulty using dynamic assessment of algebraic learning. 
Journal of Learning Disabilities, 44(4), 372–380. https://​doi.​org/​10.​1177/​00222​19411​407867
Gupta, M., Gantayat, N., & Sindhgatta, R. (2017). Intelligent math tutor: Problem-based approach to 
create cognizance. In Proceedings of the fourth (2017) ACM conference on learning@ scale (pp. 
241–244). https://​doi.​org/​10.​1145/​30514​57.​30539​95
Horbach, A., Aldabe, I., Bexte, M., Lopez de Lacalle, O., & Maritxalar, M. (2020). Linguistic Appro-
priateness and Pedagogic Usefulness of Reading Comprehension Questions. https://​oierl​dl.​github.​
io/. Accessed 10 Sept 2023
Hwang, W. Y., Hoang, A., & Tu, Y. H. (2020). Exploring authentic contexts with ubiquitous geometry to 
facilitate elementary school students’ geometry learning. Asia-Pacific Education Researcher, 29(3), 
269–283. https://​doi.​org/​10.​1007/​s40299-​019-​00476-y
Hwang, W. Y., Nurtantyana, R., Purba, S. W. D., Hariyanti, U., & Suprapto. (2023). Augmented reality 
with authentic GeometryGo app to help geometry learning and assessments. IEEE Transactions on 
Learning Technologies. https://​doi.​org/​10.​1109/​TLT.​2023.​32513​98
Jitendra, A. K., & Star, J. R. (2012). An exploratory study contrasting high- and low-achieving students’ 
percent word problem solving. Learning and Individual Differences, 22(1), 151–158. https://​doi.​org/​
10.​1016/j.​lindif.​2011.​11.​003
Khodeir, N. A., Elazhary, H., & Wanas, N. (2018). Generating story problems via controlled parameters 
in a web-based intelligent tutoring system. International Journal of Information and Learning Tech-
nology, 35(3), 199–216. https://​doi.​org/​10.​1108/​IJILT-​09-​2017-​0085
Kullberg, A., Runesson Kempe, U., & Marton, F. (2017). What is made possible to learn when using 
the variation theory of learning in teaching mathematics? ZDM - Mathematics Education, 49(4), 
559–569. https://​doi.​org/​10.​1007/​s11858-​017-​0858-4
Kurdi, G., Leo, J., Parsia, B., Sattler, U., & Al-Emari, S. (2020). A systematic review of automatic ques-
tion generation for educational purposes. International Journal of Artificial Intelligence in Educa-
tion, 30(1), 121–204. https://​doi.​org/​10.​1007/​s40593-​019-​00186-y
Lauer, T., Schmidt, F., & Võ, M. L. H. (2021). The role of contextual materials in object recognition. Sci-
entific Reports, 11, 21988. https://​doi.​org/​10.​1038/​s41598-​021-​01406-z
Swanson, H. L., Kong, J. E., & Petcu, S. D. (2019). Individual differences in math problem solving and 
executive processing among emerging bilingual children. Journal of Experimental Child Psychol-
ogy, 187, 104653. https://​doi.​org/​10.​1016/j.​jecp.​2019.​06.​006
Lin, X. F., Hwang, G. J., Wang, J., Zhou, Y., Li, W., Liu, J., & Liang, Z. M. (2022). Effects of a contextu-
alised reflective mechanism-based augmented reality learning model on students’ scientific inquiry 
learning performances, behavioural patterns, and higher order thinking. Interactive Learning Envi-
ronments. https://​doi.​org/​10.​1080/​10494​820.​2022.​20575​46
Liu, M., Rus, V., & Liu, L. (2017). Automatic chinese factual question generation. IEEE Transactions on 
Learning Technologies, 10(2), 194–204. https://​doi.​org/​10.​1109/​TLT.​2016.​25654​77

---

<!-- Page 27 -->
1 3
Education and Information Technologies	
Liu, T., Fang, Q., Ding, W., Li, H., Wu, Z., & Liu, Z. (2021). Mathematical word problem generation from 
commonsense knowledge graph and equations. In Proceedings of the 2021 conference on empirical 
methods in natural language processing (pp. 4225–44240). Association for Computational Linguistics. 
https://​doi.​org/​10.​18653/​v1/​2021.​emnlp-​main.​348
Liyanage, V., & Ranathunga, S. (2020). Multi-lingual Mathematical Word Problem Generation using Long 
Short Term Memory Networks with Enhanced Input Features. https://​github.​com/​vijini/​MWP_​gener​
ation.​git. Accessed 10 Sept 2023
Luo, J., Shan, H., Zhang, G., Yuan, G., Zhang, S., Yan, F., & Li, Z. (2021). Exploiting syntactic and seman-
tic information for textual similarity estimation. Mathematical Problems in Engineering, 2021, 1–12. 
https://​doi.​org/​10.​1155/​2021/​41867​50
Mazidi, K., & Nielsen, R. D. (2014). Linguistic considerations in automatic question generation. 52nd 
Annual Meeting of the Association for Computational Linguistics, ACL 2014 - Proceedings of the Con-
ference, 2, 321–326. https://​doi.​org/​10.​3115/​v1/​p14-​2053
Moore, S., Nguyen, H. A., Bier, N., Domadia, T., & Stamper, J. (2022). Assessing the quality of student-gen-
erated short answer questions using GPT-3. In I. Hilliger, P. J. Muñoz-Merino, T. De Laet, A. Ortega-
Arranz, & T. Farrell (Eds.), Educating for a new future: Making sense of technology-enhanced learning 
adoption. EC-TEL 2022. Lecture notes in computer science (Vol. 13450). Springer. https://​doi.​org/​10.​
1007/​978-3-​031-​16290-9_​18
Noorbehbahani, F., & Kardan, A. A. (2011). The automatic assessment of free text answers using a modi-
fied BLEU algorithm. Computers and Education, 56(2), 337–345. https://​doi.​org/​10.​1016/j.​compe​
du.​2010.​07.​013
Novak, E., & Tassell, J. L. (2017). Studying preservice teacher math anxiety and mathematics performance 
in geometry, word, and non-word problem solving. Learning and Individual Differences, 54, 20–29. 
https://​doi.​org/​10.​1016/j.​lindif.​2017.​01.​005
Pacheco-Venegas, N. D., López, G., & Andrade-Aréchiga, M. (2015). Conceptualization, development and 
implementation of a web-based system for automatic evaluation of mathematical expressions. Comput-
ers and Education, 88, 15–28. https://​doi.​org/​10.​1016/j.​compe​du.​2015.​03.​021
Pakarinen, E., & Kikas, E. (2019). Child-centered and teacher-directed practices in relation to calculation and 
word problem solving skills. Learning and Individual Differences, 70, 76–85. https://​doi.​org/​10.​1016/j.​
lindif.​2019.​01.​008
Polozov, O., O’Rourke, E., Smith, A. M., Zettlemoyer, L., Gulwani, S., & Popović, Z. (2015). Personalized 
mathematical word problem generation. In Proceedings of the 24th International Conference on Artifi-
cial Intelligence (IJCAI’15) (pp. 381–388). AAAI Press.
Prasetyanto, A. A. B., Adji, T. B., & Hidayah, I. (2020). Automatic question generator system conceptual 
model for mathematic and geometry parallel question replication. Journal of Physics: Conference 
Series, 1577(1), 012023. https://​doi.​org/​10.​1088/​1742-​6596/​1577/1/​012023
Rembert, D. M., Mack, N. A., & Gilbert, J. E. (2019). Exploring the needs and interests of fifth graders for 
personalized math word problem generation. In Proceedings of the 18th ACM international conference 
on interaction design and children (pp. 592–597). https://​doi.​org/​10.​1145/​33119​27.​33253​09
Rodrigo, A., & Peñas, A. (2017). A study about the future evaluation of question-answering systems. Knowl-
edge-Based Systems, 137, 83–93. https://​doi.​org/​10.​1016/j.​knosys.​2017.​09.​015
Sagara, T., & Hagiwara, M. (2014). Natural language neural network and its application to question-answer-
ing system. Neurocomputing, 142, 201–208. https://​doi.​org/​10.​1016/j.​neucom.​2014.​04.​048
Sundaram, S. S., & Khemani, D. (2015). Natural language processing for solving simple word problems. 
In Proceedings of the 12th international conference on natural language processing (pp. 394–402).
Shi, S., Wang, Y., Lin, C.-Y., Liu, X., & Rui, Y. (2015). Automatically Solving Number Word Problems by 
Semantic Parsing and Reasoning. Association for Computational Linguistics. http://​www.​wolfr​amalp​
ha.​com. Accessed 10 Sept 2023
Singhal, R., Goyal, S., & Henz, M. (2016). User-Defined Difficulty Levels for Automated Question Genera-
tion. https://​doi.​org/​10.​1109/​ICTAI.​2016.​126
Sobrino-Duque, R., Martínez-Rojo, N., Carrillo-de-Gea, J. M., López-Jiménez, J. J., Nicolás, J., & Fernández-
Alemán, J. L. (2022). Evaluating a gamification proposal for learning usability heuristics: Heureka. Inter-
national Journal of Human-Computer Studies, 161, 102774. https://​doi.​org/​10.​1016/j.​ijhcs.​2022.​102774 
Steuer, T., Bongard, L., Uhlig, J., & Zimmer, G. (2021). On the linguistic and pedagogical quality of auto-
matic question generation via neural machine translation. In: De Laet, T., Klemke, R., Alario-Hoyos, 
C., Hilliger, I., Ortega-Arranz, A. (Eds.), Technology-enhanced learning for a free, safe, and sustain-
able world. EC-TEL 2021. Lecture notes in computer science (Vol. 12884). Springer. https://​doi.​org/​10.​
1007/​978-3-​030-​86436-1_​22

---

<!-- Page 28 -->
Education and Information Technologies
1 3
Swanson, H. L., Lussier, C. M., & Orosco, M. J. (2013). Cognitive strategies, working memory, and growth 
in word problem solving in children with math difficulties. Journal of Learning Disabilities, 48(4), 
339–358. https://​doi.​org/​10.​1177/​00222​19413​498771
Ughade, S., & Kumbhar, S. (2020). Mathematical word problem solving using natural language process-
ing. Advances in Intelligent Systems and Computing, 1077, 423–433. https://​doi.​org/​10.​1007/​978-​
981-​15-​0936-0_​46
Verschaffel, L., Schukajlow, S., Star, J., & Van Dooren, W. (2020). Word problems in mathematics education: 
a survey. ZDM - Mathematics Education, 52(1), 1–16. https://​doi.​org/​10.​1007/​s11858-​020-​01130-4
Vicente, S., Verschaffel, L., Sánchez, R., & Múñez, D. (2022). Arithmetic word problem solving. analysis of 
singaporean and spanish textbooks. Educational Studies in Mathematics, 111(3), 375–397. https://​doi.​
org/​10.​1007/​s10649-​022-​10169-x
Wang, Z., Lan, A. S., & Baraniuk, R. G. (2021). Math word problem generation with mathematical consist-
ency and problem context constraints. In Proceedings of the 2021 conference on empirical methods in 
natural language processing (pp. 5986–5999). Association for Computational Linguistics. https://​doi.​
org/​10.​18653/​v1/​2021.​emnlp-​main.​484
Wang, K., & Su, Z. (2016). Dimensionally guided synthesis of mathematical word problems. In Proceedings of the 
twenty-fifth international joint conference on artificial intelligence (IJCAI’16) (pp. 2661–2668). AAAI Press.
Williams, S. (2011). Generating mathematical word problems. In 2011 AAAI fall symposium series.
Wong, W. K., Hsu, S. C., Wu, S. H., Lee, C. W., & Hsu, W. L. (2007). LIM-G: learner-initiating instruction 
model based on cognitive knowledge for geometry word problem comprehension. Computers and Edu-
cation, 48(4), 582–601. https://​doi.​org/​10.​1016/j.​compe​du.​2005.​03.​009
Wu, Q., Zhang, Q., & Huang, X. (2022). Automatic math word problem generation with topic-expression co-
attention mechanism and reinforcement learning. IEEE/ACM Transactions on Audio Speech and Lan-
guage Processing, 30, 1061–1072. https://​doi.​org/​10.​1109/​TASLP.​2022.​31552​84
Yang, S. J. H. (2006). International forum of Educational Technology & Society Context Aware Ubiquitous 
Learning Environments for peer-to-peer collaborative learning. Source: Journal of Educational Tech-
nology & Society, 9(1), 188–201. https://​doi.​org/​10.​2307/​jeduc​techs​oci.9.​1.​188
Yang, D. C., Tseng, Y. K., & Wang, T. L. (2017). A comparison of geometry problems in middle-grade mathe-
matics textbooks from Taiwan, Singapore, Finland, and the United States. Eurasia Journal of Mathemat-
ics, Science and Technology Education, 13(7), 2841–2857. https://​doi.​org/​10.​12973/​euras​ia.​2017.​00721a
Yang, J., Li, Y., Gao, C., & Zhang, Y. (2021). Measuring the short text similarity based on semantic and 
syntactic information. Future Generation Computer Systems, 114, 169–180. https://​doi.​org/​10.​1016/j.​
future.​2020.​07.​043
Yip, E. S. K., Wong, T. T. Y., Cheung, S. H., & Chan, K. K. W. (2020). Do children with mathematics 
learning disability in Hong Kong perceive word problems differently? Learning and Instruction, 68, 
101352. https://​doi.​org/​10.​1016/j.​learn​instr​uc.​2020.​101352
Zhang, D., Wang, L., Zhang, L., Dai, B. T., & Shen, H. T. (2018a). The Gap of Semantic Parsing: A Survey 
on Automatic Math Word Problem Solvers. http://​arxiv.​org/​abs/​1808.​07290 . Accessed 10 Sept 2023
Zhang, J., Cheung, S. K., Wu, C., & Meng, Y. (2018b). Cognitive and affective correlates of Chinese chil-
dren’s mathematical word problem solving. Frontiers in Psychology, 9, 2357. https://​doi.​org/​10.​3389/​
fpsyg.​2018.​02357
Zhang, D., Wang, L., Zhang, L., Dai, B. T., & Shen, H. T. (2019). The gap of semantic parsing: A survey 
on automatic math word problem solvers. IEEE Transactions on Pattern Analysis and Machine Intel-
ligence, 42(9), 2287–2305. https://​doi.​org/​10.​1109/​TPAMI.​2019.​29140​54
Zhang, R., Guo, J., Chen, L., Fan, Y., & Cheng, X. (2021). A review on question generation from natu-
ral language text. ACM Transactions on Information Systems (TOIS), 40(1), 1–43. https://​doi.​org/​10.​
1145/​34688​89
Zhou, Q., & Huang, D. (2019). Towards generating math word problems from equations and topics. In Pro-
ceedings of the 12th international conference on natural language generation (pp. 494–503). Associa-
tion for Computational Linguistics. https://​doi.​org/​10.​18653/​v1/​W19-​8661. Accessed 10 Sept 2023
Publisher’s Note  Springer Nature remains neutral with regard to jurisdictional claims in published maps and 
institutional affiliations.
Springer Nature or its licensor (e.g. a society or other partner) holds exclusive rights to this article under 
a publishing agreement with the author(s) or other rightsholder(s); author self-archiving of the accepted 
manuscript version of this article is solely governed by the terms of such publishing agreement and 
applicable law.

---

<!-- Page 29 -->
1 3
Education and Information Technologies	
Authors and Affiliations
Wu‑Yuin Hwang1,3 · Ika Qutsiati Utami1,2 
 *	 Ika Qutsiati Utami 
	
ika.qutsiati.utami@gmail.com
	
Wu‑Yuin Hwang 
	
wyhwang1206@gmail.com
1	
Graduate Institute of Network Learning Technology, National Central University, Taoyuan, 
Taiwan 320317, Republic of China
2	
Data Science Technology, Engineering Department, Faculty of Advanced Technology 
and Multidiscipline, Universitas Airlangga, Surabaya 60115, Indonesia
3	
Department of Computer Science and Information Engineering, National Dong Hwa University, 
Hualien 974301, Taiwan, Republic of China

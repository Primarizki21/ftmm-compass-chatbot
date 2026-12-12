---
title: "SocioMathLLM: A Multimodal Large Language Model Framework for Generating Authentic Mathematical Word Problems Driving Socialization"
source_file: "SOCIOM_1.pdf"
pages: 15
author: "Unknown"
extraction_engine: "PyMuPDF (fitz) + Tesseract OCR Fallback"
---

# SocioMathLLM: A Multimodal Large Language Model Framework for Generating Authentic Mathematical Word Problems Driving Socialization

## Executive Metadata & Abstract
- **File Source**: `SOCIOM_1.pdf`
- **Total Pages**: 15
- **Author(s)**: Unknown

### Abstract
—Large language models (LLMs) have demonstrated signiﬁcant advancements in automatic question generation (AQG), contributing to enhanced learning and teaching efﬁciency by fa- cilitating the creation of human-like educational content and as- sessment materials. However, in mathematics education, where generating extensive sets of math word problems (MWPs) requires signiﬁcant time and effort, the use of LLMs to design tasks that fostersocializationcompetenciessuchasgroupcollaboration,coop- eration,negotiation,andideas-sharingamongstudentsremainsun- explored. This study makes the ﬁrst attempt to develop a specialized multimodal LLM framework, SocioMathLLM, which integrates an innovative prompt engineering strategy to incorporate multi- modal authentic contextual information (text and image), group background information, and socialization criteria (i.e., group size, task nature, social goal, social frequency, social-quality, interaction quantity, and social interdependency) to generate MWPs aimed at fostering group socialization. SocioMathLLM was evaluated through automatic metrics, human evaluation, and LLM-based evaluation. The automatic evaluation result demonstrates good performance in generating MWPs that promote socialization with an average precision of 0.906, recall of 0.943, and F1 score of 0.925. A total of 100 evaluation cases by humans and LLM also validated the robustness of SocioMathLLM, highlighting its potential for application in collaborative mathematics learning and assessment contexts. Index Terms—Authentic math word problems (MWPs), automatic question generation (AQG), education, large language model (LLM), multimodality, socialization, technology. I. INTRODUCTION M ATHEMATICAL word problems (MWPs) constitute an important part of mathematics education worldwide [1], [2]. Historically, they have been designed to serve multiple purposes, with one of the most signiﬁcant being to bridge classroom learning and real-world contexts through applied problem solving and mathematical modeling, thereby fostering Received 27 August 2025; revised 16 January 2026 and 4 March 2026; accepted 22 March 2026. Date of publication 24 March 2026; date of current version 10 April 2026. (Corresponding author: Ika Qutsiati Utami.) Wu-YuinHwangiswiththeDepartmentofComputerScienceandInformation Engineering, National Dong Hwa University, Hualien 974, Taiwan, and also with the Graduate Institute of Network Learning Technology, National Central University, Taoyuan 320, Taiwan (e-mail: wyhwang1206@gmail.com). Ika Qutsiati Utami is with the Data Science Technology, Engineering De- partment, Faculty of Advanced Technology and Multidiscipline, Universitas Airlangga, Surabaya 60115, Indonesia, and also with the Graduate Institute of Network Learning Technology, National Central University, Taoyuan 320, Taiwan (e-mail: ika.q.utami@ftmm.unair.ac.id). Digital Object Identiﬁer 10.1109/TLT.2026.3677266 the application function of mathematics [3]. Beyond this, MWPs have been employed to engage students’ interest in mathematics, nurture creative thinking, enhance problem-solving strategies, and facilitate the acquisition and development of new mathemat- ical concepts and skills [4]. However, designing effective MWPs remains a signiﬁcant challenge for educators. Creating many high-quality MWPs that are contextually rich, pedagogically sound, and appropriately aligned with curricular goals requires both time and expertise [5], [6]. Teachers often face difﬁculties in generating diverse problem sets that address varying levels of student ability while maintaining authenticity and relevance [7], [8]. Recent advancements in large language models (LLMs) have opened new opportunities to address this issue through au- tomatic MWPs generation. LLMs can leverage vast amounts of linguistic and mathematical knowledge to create varied, context-speciﬁc, and adaptive word problems on a scale [9]. Their ability to integrate contextual details, adjust complexity, and produce personalized content has made them a promising tool for supporting teachers and enhancing students’ learning experiences [10]. While these methods hold great promise, they still face challenges for effective application in fostering mathematics socialization [11]. Within the mathematics edu- cation research community, there is currently no consensus on how to conceptualize the use of LLMs to drive collaboration, cooperation, negotiation, and idea-sharing as part of the social- ization competencies in mathematics [12], [13]. However, from a sociocultural perspective, mathematics learning is not only an individual cognitive process but also a socially mediated activity shaped by language, interaction, and participation in mathematical practices [14], [15]. Addressing this gap is crucial to ensure that LLM-generated MWPs support not only individ- ual problem-solving but also the collaborative construction of mathematical understanding. This article develops an innovative multimodal framework for generating MWPs to drive group socialization called So- cioMathLLM. It integrates three modules: 1) a multimodal contextualization module for extracting authentic contextual information from images and translating it into textual data; 2) a personalization module for processing diverse group back- ground information; and 3) a socialization module for producing MWPs for four different socialization competencies, includ- ing collaboration, cooperation, negotiation, and ideas-sharing. The contribution of this study lies in the development of a 1939-1382 © 2026 IEEE. All rights reserved, including rights for text and data mining, and training of artiﬁcial intelligence and similar technologies. Personal use is permitted, but republication/redistribution requires IEEE permission. See https://www.ieee.org/publications/rights/index.html for more information. Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore. Restrictions apply. 272 IEEE TRANSACTIONS ON LEARNING TECHNOLOGIES, VOL. 19, 2026 SocioMathLLM framework that integrates multimodal authen- tic contextual information, group background information, and socialization criteria to facilitate automatic generation of MWP for driving group socialization. In addition, conducting evaluations in automatic genera- tion of MWP is crucial because it ensures that the generated MWPs are accurate, meaningful for improving mathematical socialization, pedagogically valuable, and suitable for the tar- get audience. In this study, ﬁrst, we conducted a comparison analysis between our proposed approach and the zero-shot prompting method for MWP generation, driving socialization to scientiﬁcally validate the effectiveness and reliability of our approach. Second, we reported a more comprehensive eval- uation of our proposed framework using automatic metrics, human evaluation, and LLM-based evaluation. Then, we exam- ine whether the generated questions reﬂect group background information to guarantee personalization and contextual ﬁt of the MWP. Three research questions are addressed in this study as follows. 1) What are the differences in terms of quality of the gen- erated MWPs using SocioMathLLM compared to the zero-shot approach? 2) What are the results of automatic evaluation, human eval- uation, and LLM-based evaluation of SocioMathLLM in generating MWPs driving socialization? 3) Can the proposed SocioMathLLM create MWPs driving socialization that align with the speciﬁc group background information? II. LITERATURE REVIEW A. Socio-Cultural and Socio-Cognitive Perspective of Mathematics Socialization refers to the process of entering a new social context and acquiring knowledge, skills, and behavior to act in and become part of this context [16]. Socialization can enable groups to develop the appropriate attitude and action for knowl- edge transfer in collaboration with partners [17]. This process is critical for the development of personal identity and social interactions [18]. Literature has also considered the important role of peer groups in socialization, elucidating how children establish shared understandings, negotiate rules and identities, and create friendships and peer culture within their activities [16]. According to Vygotsky, human beings learn and grow within a speciﬁc historical and cultural environment [17]. This is why human learning should be understood in the context of the social and cultural environment in which they exist. Children ﬁrst learn from social activities and then internalize them into their own mental structures. Among other things, socialization events provide possibilities to share explanations of mathematical thinking [19]. In addition, students’ socialization can be promoted through collaborative and cooperative learning, and to achieve this, how teachers design and organize mathematics tasks to facilitate col- laboration and cooperation is particularly important [17]. Coop- eration has become the theme of social development nowadays [20]. Cooperative learning is widely recognized as a pedagogical practicethatpromoteslearningandsocializationamongstudents across different subject domains [21]. Moreover, within a socio- cultural perspective, learning mathematics involves participa- tion in certain established mathematics cultural practices [22]. Consequently, the types of communication, as well as activities in which teachers involve students, such as collaboration and cooperation, inﬂuence the cultural meanings about mathemat- ics that students develop [23]. Furthermore, in mathematics problem-solving, communication is important in developing mathematical understanding [15]. From a sociocultural perspec- tive, students who share their reasoning about ideas with others (ideas-sharing) and listen to others share their thinking create an understanding of culturally established mathematical practices [24]. The Principles and Standards for School Mathematics also identiﬁed the importance of communication in the learning and understanding of mathematics [25]. Through communication, ideas become objects of reﬂection, reﬁnement, discussion, and amendment [26]. Moreover, based on Vygotsky’s theories in mathematics education, communication is a cultural tool, and language is a human instrument of communication [14]. Indi- viduals come to learn the meanings of a culture by internalizing the meanings and being transformed by them as they learn to speak the language of the culture. Thus, students create their own knowledge and develop mathematical meanings as they learn to explain and justify their thinking to others. As they learn to speak mathematical language, they transform their thinking intomathematical concepts. Mathematical languagecomes from society, and thought (concept) comes from the individual [15]. In addition, according to social cognitive theory (SCT), in- dividuals form their self-efﬁcacy beliefs by interpreting infor- mation from four sources: mastery experience, vicarious expe- rience, social persuasions, and physiological or affective states [27]. Furthermore, in the social cognitive theoretical framework, human functioning is viewed as the product of the reciprocal inﬂuences of personal, behavioral, and environmental determi- nants. A person’s abilities could be physically and psycholog- ically different from each other due to their growth environ- ment and social practices. SCT emphasized the bidirectional inﬂuence between personal, environmental factors, and behavior [28]. Mathematics socialization remains under-theorized and under-researched in mathematics education [29]. Few studies have speciﬁcally investigated mathematical socialization [19]. According to Barwell [30], socialization is usually considered in terms of communicative and interactive activities. Mathematics socialization encompasses the experiences that individuals and groups have within various mathematical contexts [31]. These interactions at school, at home, or in the community reinforce or discourage meaningful mathematical interactions. It is through these experiences that learners come to hold beliefs and expecta- tions regarding their ability to perform in mathematical contexts. While students are learning mathematics, they are also learning how it is deﬁned, how valuable it is, how it is to be learned, who should learn it, and what mathematical reasoning requires [4]. B. Potential of Prompt Engineering for LLMs in Automatic Question Generation (AQG) AQG is the process of generating syntactically ﬂuent and semantically relevant questions from an input context [32]. Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore. Restrictions apply.

## Structural Content (Page-by-Page Extraction)

<!-- Page 1 -->
IEEE TRANSACTIONS ON LEARNING TECHNOLOGIES, VOL. 19, 2026
271
SocioMathLLM: A Multimodal Large Language
Model Framework for Generating Authentic
Mathematical Word Problems Driving Socialization
Wu-Yuin Hwang
and Ika Qutsiati Utami
Abstract—Large language models (LLMs) have demonstrated
signiﬁcant advancements in automatic question generation (AQG),
contributing to enhanced learning and teaching efﬁciency by fa-
cilitating the creation of human-like educational content and as-
sessment materials. However, in mathematics education, where
generating extensive sets of math word problems (MWPs) requires
signiﬁcant time and effort, the use of LLMs to design tasks that
fostersocializationcompetenciessuchasgroupcollaboration,coop-
eration,negotiation,andideas-sharingamongstudentsremainsun-
explored. This study makes the ﬁrst attempt to develop a specialized
multimodal LLM framework, SocioMathLLM, which integrates
an innovative prompt engineering strategy to incorporate multi-
modal authentic contextual information (text and image), group
background information, and socialization criteria (i.e., group size,
task nature, social goal, social frequency, social-quality, interaction
quantity, and social interdependency) to generate MWPs aimed
at fostering group socialization. SocioMathLLM was evaluated
through automatic metrics, human evaluation, and LLM-based
evaluation. The automatic evaluation result demonstrates good
performance in generating MWPs that promote socialization with
an average precision of 0.906, recall of 0.943, and F1 score of 0.925.
A total of 100 evaluation cases by humans and LLM also validated
the robustness of SocioMathLLM, highlighting its potential for
application in collaborative mathematics learning and assessment
contexts.
Index
Terms—Authentic
math
word
problems
(MWPs),
automatic question generation (AQG), education, large language
model (LLM), multimodality, socialization, technology.
I. INTRODUCTION
M
ATHEMATICAL word problems (MWPs) constitute an
important part of mathematics education worldwide [1],
[2]. Historically, they have been designed to serve multiple
purposes, with one of the most signiﬁcant being to bridge
classroom learning and real-world contexts through applied
problem solving and mathematical modeling, thereby fostering
Received 27 August 2025; revised 16 January 2026 and 4 March 2026;
accepted 22 March 2026. Date of publication 24 March 2026; date of current
version 10 April 2026. (Corresponding author: Ika Qutsiati Utami.)
Wu-YuinHwangiswiththeDepartmentofComputerScienceandInformation
Engineering, National Dong Hwa University, Hualien 974, Taiwan, and also
with the Graduate Institute of Network Learning Technology, National Central
University, Taoyuan 320, Taiwan (e-mail: wyhwang1206@gmail.com).
Ika Qutsiati Utami is with the Data Science Technology, Engineering De-
partment, Faculty of Advanced Technology and Multidiscipline, Universitas
Airlangga, Surabaya 60115, Indonesia, and also with the Graduate Institute
of Network Learning Technology, National Central University, Taoyuan 320,
Taiwan (e-mail: ika.q.utami@ftmm.unair.ac.id).
Digital Object Identiﬁer 10.1109/TLT.2026.3677266
the application function of mathematics [3]. Beyond this, MWPs
have been employed to engage students’ interest in mathematics,
nurture creative thinking, enhance problem-solving strategies,
and facilitate the acquisition and development of new mathemat-
ical concepts and skills [4]. However, designing effective MWPs
remains a signiﬁcant challenge for educators. Creating many
high-quality MWPs that are contextually rich, pedagogically
sound, and appropriately aligned with curricular goals requires
both time and expertise [5], [6]. Teachers often face difﬁculties
in generating diverse problem sets that address varying levels of
student ability while maintaining authenticity and relevance [7],
[8].
Recent advancements in large language models (LLMs) have
opened new opportunities to address this issue through au-
tomatic MWPs generation. LLMs can leverage vast amounts
of linguistic and mathematical knowledge to create varied,
context-speciﬁc, and adaptive word problems on a scale [9].
Their ability to integrate contextual details, adjust complexity,
and produce personalized content has made them a promising
tool for supporting teachers and enhancing students’ learning
experiences [10]. While these methods hold great promise,
they still face challenges for effective application in fostering
mathematics socialization [11]. Within the mathematics edu-
cation research community, there is currently no consensus on
how to conceptualize the use of LLMs to drive collaboration,
cooperation, negotiation, and idea-sharing as part of the social-
ization competencies in mathematics [12], [13]. However, from
a sociocultural perspective, mathematics learning is not only
an individual cognitive process but also a socially mediated
activity shaped by language, interaction, and participation in
mathematical practices [14], [15]. Addressing this gap is crucial
to ensure that LLM-generated MWPs support not only individ-
ual problem-solving but also the collaborative construction of
mathematical understanding.
This article develops an innovative multimodal framework
for generating MWPs to drive group socialization called So-
cioMathLLM. It integrates three modules: 1) a multimodal
contextualization module for extracting authentic contextual
information from images and translating it into textual data;
2) a personalization module for processing diverse group back-
ground information; and 3) a socialization module for producing
MWPs for four different socialization competencies, includ-
ing collaboration, cooperation, negotiation, and ideas-sharing.
The contribution of this study lies in the development of a
1939-1382 © 2026 IEEE. All rights reserved, including rights for text and data mining, and training of artiﬁcial intelligence and similar technologies.
Personal use is permitted, but republication/redistribution requires IEEE permission. See https://www.ieee.org/publications/rights/index.html for more information.
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 2 -->
272
IEEE TRANSACTIONS ON LEARNING TECHNOLOGIES, VOL. 19, 2026
SocioMathLLM framework that integrates multimodal authen-
tic contextual information, group background information, and
socialization criteria to facilitate automatic generation of MWP
for driving group socialization.
In addition, conducting evaluations in automatic genera-
tion of MWP is crucial because it ensures that the generated
MWPs are accurate, meaningful for improving mathematical
socialization, pedagogically valuable, and suitable for the tar-
get audience. In this study, ﬁrst, we conducted a comparison
analysis between our proposed approach and the zero-shot
prompting method for MWP generation, driving socialization
to scientiﬁcally validate the effectiveness and reliability of our
approach. Second, we reported a more comprehensive eval-
uation of our proposed framework using automatic metrics,
human evaluation, and LLM-based evaluation. Then, we exam-
ine whether the generated questions reﬂect group background
information to guarantee personalization and contextual ﬁt of
the MWP. Three research questions are addressed in this study as
follows.
1) What are the differences in terms of quality of the gen-
erated MWPs using SocioMathLLM compared to the
zero-shot approach?
2) What are the results of automatic evaluation, human eval-
uation, and LLM-based evaluation of SocioMathLLM in
generating MWPs driving socialization?
3) Can the proposed SocioMathLLM create MWPs driving
socialization that align with the speciﬁc group background
information?
II. LITERATURE REVIEW
A. Socio-Cultural and Socio-Cognitive Perspective of
Mathematics
Socialization refers to the process of entering a new social
context and acquiring knowledge, skills, and behavior to act in
and become part of this context [16]. Socialization can enable
groups to develop the appropriate attitude and action for knowl-
edge transfer in collaboration with partners [17]. This process
is critical for the development of personal identity and social
interactions [18]. Literature has also considered the important
role of peer groups in socialization, elucidating how children
establish shared understandings, negotiate rules and identities,
and create friendships and peer culture within their activities
[16]. According to Vygotsky, human beings learn and grow
within a speciﬁc historical and cultural environment [17]. This
is why human learning should be understood in the context
of the social and cultural environment in which they exist.
Children ﬁrst learn from social activities and then internalize
them into their own mental structures. Among other things,
socialization events provide possibilities to share explanations
of mathematical thinking [19].
In addition, students’ socialization can be promoted through
collaborative and cooperative learning, and to achieve this, how
teachers design and organize mathematics tasks to facilitate col-
laboration and cooperation is particularly important [17]. Coop-
eration has become the theme of social development nowadays
[20]. Cooperative learning is widely recognized as a pedagogical
practicethatpromoteslearningandsocializationamongstudents
across different subject domains [21]. Moreover, within a socio-
cultural perspective, learning mathematics involves participa-
tion in certain established mathematics cultural practices [22].
Consequently, the types of communication, as well as activities
in which teachers involve students, such as collaboration and
cooperation, inﬂuence the cultural meanings about mathemat-
ics that students develop [23]. Furthermore, in mathematics
problem-solving, communication is important in developing
mathematical understanding [15]. From a sociocultural perspec-
tive, students who share their reasoning about ideas with others
(ideas-sharing) and listen to others share their thinking create an
understanding of culturally established mathematical practices
[24]. The Principles and Standards for School Mathematics also
identiﬁed the importance of communication in the learning and
understanding of mathematics [25]. Through communication,
ideas become objects of reﬂection, reﬁnement, discussion, and
amendment [26]. Moreover, based on Vygotsky’s theories in
mathematics education, communication is a cultural tool, and
language is a human instrument of communication [14]. Indi-
viduals come to learn the meanings of a culture by internalizing
the meanings and being transformed by them as they learn to
speak the language of the culture. Thus, students create their
own knowledge and develop mathematical meanings as they
learn to explain and justify their thinking to others. As they learn
to speak mathematical language, they transform their thinking
intomathematical concepts. Mathematical languagecomes from
society, and thought (concept) comes from the individual [15].
In addition, according to social cognitive theory (SCT), in-
dividuals form their self-efﬁcacy beliefs by interpreting infor-
mation from four sources: mastery experience, vicarious expe-
rience, social persuasions, and physiological or affective states
[27]. Furthermore, in the social cognitive theoretical framework,
human functioning is viewed as the product of the reciprocal
inﬂuences of personal, behavioral, and environmental determi-
nants. A person’s abilities could be physically and psycholog-
ically different from each other due to their growth environ-
ment and social practices. SCT emphasized the bidirectional
inﬂuence between personal, environmental factors, and behavior
[28]. Mathematics socialization remains under-theorized and
under-researched in mathematics education [29]. Few studies
have speciﬁcally investigated mathematical socialization [19].
According to Barwell [30], socialization is usually considered in
terms of communicative and interactive activities. Mathematics
socialization encompasses the experiences that individuals and
groups have within various mathematical contexts [31]. These
interactions at school, at home, or in the community reinforce or
discourage meaningful mathematical interactions. It is through
these experiences that learners come to hold beliefs and expecta-
tions regarding their ability to perform in mathematical contexts.
While students are learning mathematics, they are also learning
how it is deﬁned, how valuable it is, how it is to be learned, who
should learn it, and what mathematical reasoning requires [4].
B. Potential of Prompt Engineering for LLMs in Automatic
Question Generation (AQG)
AQG is the process of generating syntactically ﬂuent and
semantically relevant questions from an input context [32].
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 3 -->
HWANG AND UTAMI: SOCIOMATHLLM: A MULTIMODAL LLM FRAMEWORK FOR GENERATING AUTHENTIC MWP DRIVING SOCIALIZATION
273
Historically, research in question generation relied heavily on
rule-based methods [3]. These approaches utilized hand-written
rules, linguistic features (such as Part-of-Speech) tags, entities,
and syntax labels), and language resources (e.g., WordNet) that
necessitatedadeepunderstandingoflinguistics[33].Rule-based
AQG methods often focus on transforming declarative sentences
into questions using syntactic patterns and semantic constraints.
While effective to some extent, these methods required exten-
sive manual effort and expertise, limiting their scalability and
adaptability to diverse educational content. Shifting focus to
the broader applications of LLMs in education, these models
have revolutionized the ﬁeld with their vast capabilities [34].
LLMs are an evolution of pretrained language models (PLMs)
with much larger model sizes, signiﬁcantly more data, and much
longer training times. In addition to improved performance on
downstream tasks, LLMs demonstrate novel capabilities (emer-
gent abilities), such as in-context learning, instruction following,
and step-by-step reasoning [35]. With these new abilities, their
usage has become widespread, particularly in the ﬁeld of edu-
cation.
For instance, ChatGPT, one of the most prominent tools pow-
ered by LLMs, has been shown to support teachers in designing
instructional materials, lesson outlines, and classroom activities
[36]. On a broader scale, it can generate a complete course
syllabus [37]. At a more detailed level, the tool can leverage
its extensive knowledge base to create targeted lesson plans and
tailored learning tasks [38]. According to Topsakal and Topsakal
[39], ChatGPT can also be used to generate conversational dia-
logues that facilitate foreign language learning. Zhai [40] further
illustrated its application in designing assessments aligned with
speciﬁc performance standards. In addition, Abdelghani et al.
[41] utilized GPT-3 to provide prompts that stimulated primary
school students’ question-asking abilities. Collectively, these
studies emphasize the broad capabilities of LLMs in education,
ranging from content and activity generation to feedback provi-
sion and assessment design.
More speciﬁcally, within the domain of automatic MWP
generation,recentstudieshaveexploredtheapplicationofLLMs
to design, adapt, and reﬁne problem statements for educa-
tional purposes. For example, some researchers have employed
LLMs to automatically generate MWPs with varying levels
of difﬁculty, enabling alignment with students’ grade levels
and cognitive abilities [2], [7], [8]. Others have examined the
capacity of LLM models to improve the linguistic quality and
contextual authenticity of problems, ensuring that tasks are not
only mathematically valid but also engaging and accessible [34],
[42]. Collectively, this body of work highlights the potential of
LLMs in automating MWP generation, with implications for
scaling instructional resources and supporting adaptive learning
environments.
Moreover, an emerging line of research emphasizes the role
of prompt engineering techniques in enhancing the quality of
question generation with LLMs. By carefully designing prompts
through methods such as chain-of-thought (CoT) prompting,
few-shot exemplars, or role-based instructions, researchers have
been able to improve not only the grammaticality and clarity of
generated questions but also their alignment with pedagogical
TABLE I
EXISTING PROMPT ENGINEERING TECHNIQUES
goals [43]. In the context of MWP generation, prompt engi-
neering has been shown to increase the mathematical validity,
contextual relevance, and cognitive demand of the problems
produced, reducing common issues such as unsolvable tasks [7].
Furthermore, the effective prompt design is not only a technical
optimization but also a pedagogical tool, enabling educators and
researchers to steer LLM outputs toward curriculum-aligned and
learner-centered outcomes [44]. Table I summarizes the existing
prompt engineering techniques for improving output quality by
LLM.
III. PROPOSED FRAMEWORK: SOCIOMATHLLM
In the present study, we generated MWPs for driving four
different socialization competencies (i.e., collaboration, coop-
eration, negotiation, and ideas-sharing) by instructing the LLM
with four prompt strategies, each differing in socialization skill
criteria. These prompts followed speciﬁc techniques and gen-
eration criteria derived from the literature review and expert
review. The proposed prompt engineering method to generate
MWPs for driving socialization mainly has three modules (see
Fig. 1). In the contextualization module, the prompt encouraged
the model to generate ﬁve candidates of MWPs as the original
base of the problem. To ensure the outputs were relevant to
geometry topics, we embedded authentic contextual information
directly related to 2-D geometric shapes, including their real-
world measurement properties such as length and width. The
prompts incorporated multimodal contextual information, such
as annotated diagrams and real-life photographs of objects such
as tiles, windows, or playgrounds, to strengthen the connection
between abstract geometric concepts and tangible experiences.
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 4 -->
274
IEEE TRANSACTIONS ON LEARNING TECHNOLOGIES, VOL. 19, 2026
Fig. 1.
Proposed SocioMathLLM framework.
Fig. 2.
Example of image data and the corresponding authentic contextual information.
For example, a problem might include an image of a classroom
ﬂoor plan with labeled dimensions or a photo of a triangular gar-
den with a value of side lengths, prompting students to apply ge-
ometric reasoning in realistic contexts. To enhance authenticity,
in this stage, the prompts were designed around scenarios from
students’ daily lives, ensuring the tasks were meaningful and
situated in familiar environments (see Fig. 2). We also integrated
a set of explicit rules for LLM to ensure contextual accuracy and
proper alignment with real-world applications. In this module,
the prompts were augmented with zero-shot instructions to make
the LLM generate problems without relying on pre-existing
examples,therebytestingitsabilitytoconstructauthenticMWPs
from context alone. These zero-shot prompts explicitly guided
the model to embed real-world scenarios, measurement data, and
everyday objects into the problem statement. When combined
with multimodal inputs such as labeled images of geometric
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 5 -->
HWANG AND UTAMI: SOCIOMATHLLM: A MULTIMODAL LLM FRAMEWORK FOR GENERATING AUTHENTIC MWP DRIVING SOCIALIZATION
275
objects, the zero-shot approach encouraged the LLM to infer
spatial relationships and measurement properties autonomously.
This design ensured that the resulting geometry MWPs were
not only mathematically accurate but also contextually rich,
grounded in authentic environments familiar to students.
In the personalization module, we provide a persona of two
students in one group to the LLM prompt by giving their back-
ground information, such as group size, gender, socio-economic
status, cognitive level, reading comprehension level, mathe-
matics response time, demographic data, and their learning
progress. This personalization ensured that the generated MWPs
were tailored to the students’ educational needs and cognitive
characteristics. At this stage, the ﬁve candidate MWPs produced
in the ﬁrst stage were fed back into the model along with CoT
prompting instructions. The LLM was guided to review each
candidate systematically, evaluating them against key mathe-
matics criteria, such as problem answerability, structure and
clarity, supporting multiple solution strategies, and alignment
with students’ background information. Through step-by-step
reasoning, the model compared the ﬁve options and selected the
single best MWP to advance to the next stage of reﬁnement.
This CoT-based evaluation process increased the quality and
educational relevance of the ﬁnal problem while ensuring it was
both context-sensitive and pedagogically appropriate.
In the socialization module, the most suitable candidate of
MWP selected from the previous stage was used as the basis for
a redesign and modiﬁcation process. The personalized problem
was reﬁned to align with targeted socialization competencies,
speciﬁcally collaboration, cooperation, negotiation, and idea-
sharing. To achieve this, we developed four distinct prompts,
each embedding a clear deﬁnition and explicit criteria for one
of the socialization skills. These prompts served as structured
guidelinesfortheLLM,ensuringthatthegeneratedMWPscould
elicit the intended type of group interaction. To further enhance
the quality of interactional discourse, we employed a few-shot
prompting method that provided the LLM with examples of
instructional hints directed at students. The few-shot prompt-
ing demonstrated how to guide students to interact effectively
during problem-solving. These instructions included prompts
for exchanging ideas, dividing tasks, justifying reasoning, and
coconstructing solutions collaboratively. By learning from these
structured instructional patterns, the LLM was able to generate
MWPs that incorporated clear guidance, encouraging students to
engage in meaningful interaction. This combination of explicit
socializationcriteriaandfew-shotinstructionalcuesensuredthat
the ﬁnal MWPs supported both mathematical reasoning and the
development of socialization skills. Fig. 3 shows the details of
the proposed prompt design, and Fig. 5 shows an example of the
generated MWPs.
Furthermore, in this study, we designed a set of well-deﬁned
criteria to guide the LLM in generating meaningful MWPs that
foster socialization skills (see Tables II, III, and XI). The criteria
development process began by clearly articulating the goals
and learning objectives for integrating social interaction into
mathematical problem-solving. After that, we identiﬁed key fac-
tors inﬂuencing these objectives through an extensive review of
relevant literature. To ensure that each criterion was measurable,
TABLE II
DEVELOPED CRITERIA USED TO GENERATE AND EVALUATE THE
AUTHENTICITY AND LINGUISTIC ASPECTS OF MWPS
TABLE III
DEVELOPED CRITERIA USED TO GENERATE AND EVALUATE THE
MATHEMATICAL ASPECT OF MWPS
realistic, and aligned with the intended educational outcomes,
we consulted with experts for feedback and validation. The
criteria were also subjected to iterative review and reﬁnement,
allowing for adjustments based on emerging insights and evolv-
ing instructional needs. This systematic approach ensured that
the LLM-generated MWPs were both pedagogically sound and
effective in promoting socialization competencies.
IV. METHOD
Our study consists of two parts. We use modern LLMs
for generating MWPs automatically in the ﬁrst part through
various prompting strategies. Training a language model from
scratch or ﬁne-tuning the available models is expensive due to
constraints in the availability of educational data and the cost
associated with training. Therefore, in this study, MWPs for
driving socialization were generated using the GPT-4o model
developed by OpenAI through its ofﬁcial API. The deployment
process involved designing structured prompts that explicitly
speciﬁed mathematical topics integrated with authenticity crite-
ria, student background characteristics, contextual constraints,
linguistic requirements, and targeted socialization objectives.
These prompts were programmatically submitted to the GPT-4o
model via secure API calls, enabling automated and scalable
batch generation of MWPs. The overall system architecture
incorporated input validation mechanisms, prompt templating,
response parsing, and postprocessing steps to ensure mathe-
matical coherence, contextual relevance, and alignment with
predeﬁned socialization outcomes. No additional ﬁne-tuning
was conducted; instead, the model leveraged its pretrained
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 6 -->
276
IEEE TRANSACTIONS ON LEARNING TECHNOLOGIES, VOL. 19, 2026
Fig. 3.
Proposed prompt design.
knowledge to generate contextually grounded and pedagogically
appropriate problems. MWPs were generated using default API
parameters (temperature = 1, top_p = 1, frequency penalty = 0,
and presence penalty = 0), allowing balanced creativity while
maintaining response stability, consistency, and completeness.
Each prompt was executed in three iterations, and the generated
outputs were compared to assess consistency and alignment with
the intended socialization objectives. The MWPs driving social-
ization were generated for an elementary school-level geometry
course comprising topics ranging from single 2-dimensional
(2-D) shapes, such as rectangles, squares, triangles, parallel-
ograms, and trapezium to compound 2-D shapes. We provide
domain-speciﬁc information or context on these topics to the
LLM model for problem generation.
Inthesecondpart,weperformautomaticevaluationsusingau-
tomatic metrics, human evaluation, and LLM-based evaluation
to assess the quality of generated MWPs driving socialization.
We also conducted statistical tests to examine the interrater
reliability using the Intraclass Correlation Coefﬁcient (ICC)
between human evaluation conducted by mathematics teachers
and LLM-based evaluation.
A. Developed Criteria
In this study, we developed different criteria derived from a
literature review and expert review to instruct LLM to generate
meaningful output for MWPs driving socialization. There are
three established criteria, including authenticity and linguistics
(see Table II), mathematics (see Table III), and socialization (see
Table XI).
B. Evaluation Metrics
To assess the quality of the generated MWPs designed
to foster socialization, we employed a combination of auto-
matic evaluation, human evaluation, and LLM-based evaluation.
For automatic assessment, we applied several metrics such as
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 7 -->
HWANG AND UTAMI: SOCIOMATHLLM: A MULTIMODAL LLM FRAMEWORK FOR GENERATING AUTHENTIC MWP DRIVING SOCIALIZATION
277
BLEU (Bilingual Evaluation Understudy), METEOR, ROUGE-
L, BLEURT, and BERT-based semantic similarity metrics using
precision, recall, and F1-score to measure linguistic and con-
textual alignment between the generated MWPs and reference
problems. BLEU scores provided insights into the lexical preci-
sion of the generated text, while BERT-based evaluation offered
a deeper semantic analysis, capturing meaning beyond surface-
level word overlap. In addition, METEOR, ROUGE-L, and
BLEURT are complementary automatic evaluation metrics used
to assess the quality of generated problems by measuring lexical
overlap (METEOR), structural similarity (ROUGE-L), and se-
mantic similarity and overall generation quality (BLEURT) be-
tween generated outputs and reference problems. Complement-
ing these automated methods, we conducted a human evaluation
by employing ﬁve mathematics teachers as raters who assessed
each MWP against a rubric developed in this study. All teachers
had more than ﬁve years of experience teaching mathematics,
including geometry instruction, MWPs design, and facilitation
of group-based learning. Before scoring, they attended an ori-
entation session on the evaluation rubric, covering the scoring
criteria and example cases. The raters then completed a calibra-
tion activity by independently scoring a shared set of sample
problems and discussing their results to align interpretations.
During the main evaluation, rating disagreements were resolved
through structured discussion and reference to the rubric until
consensus was achieved. The rubric is derived from the criteria
in Tables II, III, and XI. Each problem was scored on a 5-point
scale, and ICC was calculated to ensure consistency across eval-
uators. We also implemented an LLM-based evaluation, where
the LLM, instructed with our developed criteria, reviewed and
scored the generated MWPs. This process leveraged the LLM’s
ability to perform comparative judgments and reason through
the alignment of each problem with socialization competencies.
The combination of automatic metrics, human expert review,
and LLM-based evaluation provided a triangulated assessment
approach, ensuring the performance of the proposed method and
the educational effectiveness of the generated MWPs.
V. RESULT AND DISCUSSION
A. RQ1. What are the Differences in Terms of Quality of the
Generated MWPs Using SocioMathLLM Compared to the
Zero-Shot Approach?
In this study, we conducted a comparative analysis of the
LLM-generated MWPs produced with and without our pro-
posed method. We analyze the quality of the generated MWPs
driving socialization by comparing the proposed method with
the zero-shot prompting method using automatic metrics and
LLM-based evaluation across four dimensions, i.e., authenticity
and linguistics, mathematics, personalization, and socialization.
Each criterion is rated by LLM on a scale of 1 to 5. In addition,
the researchers assist in validating the evaluations performed
by LLMs. The result of automatic evaluation comparison in
Table IV indicates that SocioMathLLM substantially outper-
formed the zero-shot baseline across both surface-level and
semantic evaluation metrics. On BLEU, the model’s score in-
creased from 0.002 to 0.408, indicating a large improvement
TABLE IV
PERFORMANCE COMPARISON
TABLE V
PERFORMANCE COMPARISON BETWEEN WITH AND WITHOUT THE PROPOSED
METHOD USING LLM-BASED EVALUATION
in n-gram overlap with reference texts. Using a BERT-based
semantic metric, we also observed improvements in precision
(0.859 to 0.906, +0.047), recall (0.778 to 0.943, +0.165), and F1
(0.817 to 0.925, +0.108). The particularly large gain in BERT
recall suggests SocioMathLLM produces output that covers
substantially more of the reference content, while the increase in
precision indicates fewer irrelevant or incorrect elements. Fur-
thermore, SocioMathLLM achieves higher ROUGE-L scores
(0.570 compared with 0.124) and METEOR scores (0.665 com-
pared with 0.076), indicating notable improvements in structural
coherence and lexical alignment with the reference problems.
In addition, the BLEURT score is higher for SocioMathLLM
(0.485 compared with 0.343), suggesting enhanced semantic
similarity and overall generation quality. Collectively, these
results demonstrate the effectiveness of the proposed approach
in generating better-quality MWPs than zero-shot prompting.
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 8 -->
278
IEEE TRANSACTIONS ON LEARNING TECHNOLOGIES, VOL. 19, 2026
TABLE VI
EVALUATION METRICS RELATING TO THE QUALITY OF THE MWP GENERATED
BY THE PROPOSED MODELS (CONSIDERING CONTEXTUAL INFORMATION AND
THE ORIGINAL GENERATED MWP)
The LLM-based evaluation comparison in Table V also in-
dicates that applying our criteria and prompting strategies led
to problems that were more contextually authentic, more con-
textualized, and required a higher level of reasoning with better
engagement. Zero-shot problems tend to be simpler and discon-
nected from realistic contexts (¯x = 2.790). Furthermore, both
methods create answerable and structurally clear problems, but
the SocioMathLLM outperforms in supporting multiple solution
paths (¯x = 4.890) and cognitive demand (¯x = 4.620), which is
crucialforopen-endeddiscussionandhigherordermathematical
thinking. Furthermore, SocioMathLLM provides MWPs that
are more meaningful and offer greater linguistic richness and
appropriate math challenges, whereas zero-shot problems are
overly simplistic and less personalized. In terms of scope person-
alization, SocioMathLLM achieved a substantially higher mean
score (¯x = 4.590) compared to zero-shot prompting (¯x = 1.580),
indicating its capability to produce MWPs tailored to learners’
backgrounds and contexts. Regarding linguistic complexity, So-
cioMathLLM also performed better (¯x = 4.290), suggesting
that it generates problems with richer and more contextually
appropriate language structures. Similarly, for mathematical
complexity, SocioMathLLM obtained a higher mean score (¯x
= 3.810) than zero-shot prompting (¯x = 2.960), reﬂecting its
effectiveness in crafting problems with more suitable mathe-
matical depth and challenge.
Most importantly, SocioMathLLM performed better in all
socialization criteria, indicating the proposed method gener-
ates MWPs that are explicitly designed for social interaction,
supporting group problem-solving, shared responsibility, and
peer dialogue. This is nearly absent in zero-shot MWP gen-
eration. Our proposed method is better aligned with social-
ization objectives and more effective in eliciting collabora-
tive discourse among students. In contrast, the MWPs gen-
erated without our method tended to lack clear social in-
teraction cues and demonstrated fewer connections to real-
life contexts that affect meeting the targeted educational
goals.
B. RQ2. What are the Results of Automatic Evaluation,
Human Evaluation, and LLM-Based Evaluation of
SocioMathLLM in Generating MWPs Driving Socialization?
This study found that the BLEU score in Table VI, which
measures n-gram, is relatively low. A mean score of 0.153
suggests that the exact wording and phrasing of the generated
MWPs differ substantially from the reference text. This is not
unexpected for open-ended tasks such as MWP generation for
socialization, where semantic equivalence is often more impor-
tant than literal word matching. BLEU is an automatic metric
used to evaluate the similarity between generated text and refer-
ence texts. It is computed by measuring the overlap of n-grams
(continuous sequences of words) between the generated text
and the reference, typically using precision scores for unigrams,
bigrams, trigrams, andfour-grams. TheBLEUscoreranges from
0 to 1, with higher scores indicating greater similarity to the
reference text. In the context of MWP generation, BLEU pro-
vides a reproducible way to assess the linguistic and structural
consistency of model outputs. While it does not capture the
semantic correctness or pedagogical quality of problems fully,
it complements human evaluation by quantifying how reliably
the model generates problems that follow the intended patterns
and structures necessary to drive socialization in collaborative
learning. In such contexts, BLEU scores tend to underestimate
quality when surface forms vary. However, the BERT scores
show a high degree of semantic similarity between the generated
and reference MWPs. The precision score (0.853) indicates
that most of the content in the generated MWPs is relevant
and matches well with contextual information as the reference.
Recall score (0.906) suggests that the generated MWPs captured
almost all the important contextual information as input. In
addition, the F1 score (0.879) balances both precision and recall,
afﬁrming that the generated MWPs are not only semantically rel-
evant but also consistently aligned with the intent and structure
of the input information. The low standard deviations (in the
range 0.01–0.013) across BERT metrics further indicate stable
performance across examples, showing the model generates se-
mantically consistent MWPs. Furthermore, the mean ROUGE-L
score of 0.465 indicates consistent structural alignment with the
reference texts, while the mean METEOR score of 0.562 reﬂects
stable lexical similarity across instances. The mean BLEURT
score suggests comparatively consistent semantic quality among
the generated outputs. Overall, these results indicate that the
proposed method produces reliable and semantically coherent
MWPs.
Moreover, the automatic evaluation also examines how au-
tomatically the ﬁnal generated MWPs align with the original-
based MWPs across four targeted social competencies, using
both surface-level and semantic-level metrics (see Fig. 4). We
found that collaboration-related MWPs show the highest perfor-
mance in all automatic metrics. The high BLEU-4 score shows
strong consistency in word choice and structure compared to the
original base MWPs. In addition, the high score of BERT Recall
and F1 score also indicates that generated MWPs successfully
capture the full meaning and intent of the references and conﬁrm
consistent quality. This may reﬂect the fact that collaboration-
focused scenarios have more standardized structures and re-
curring vocabulary (e.g., shared tasks, mutual roles), making
them easier for the model to replicate accurately. In addition,
this performance may reﬂect the clear roles, shared tasks, and
structured interactions typically involved in collaborative tasks,
which are more easily captured by both lexical and semantic
measures.
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 9 -->
HWANG AND UTAMI: SOCIOMATHLLM: A MULTIMODAL LLM FRAMEWORK FOR GENERATING AUTHENTIC MWP DRIVING SOCIALIZATION
279
TABLE VII
AVERAGE AUTOMATIC EVALUATION SCORES AND INTERRATER RELIABILITY SCORES FOR DIFFERENT SOCIALIZATION COMPETENCIES BY HUMAN EVALUATOR AND
LLM, CONSIDERING AUTHENTICITY AND LINGUISTIC ASPECT
Fig. 4.
Average automatic evaluation scores for different socialization com-
petencies (considering original MWP and modiﬁed MWP).
Cooperation-related MWPs also demonstrated strong seman-
tic alignment, although with a lower BLEU score than collabora-
tion MWPs. This ﬁnding suggests that while generated problems
differ more in wording, they still capture the essential meaning
and instructional content of reference MWPs. The difference
between BLEU and BERT metrics here highlights the ﬂexibility
in language use in cooperative settings, which may vary more in
phrasing and task structure than collaborative ones. In addition,
the negotiation MWPs score slightly lower than cooperation
but still exhibit strong semantic ﬁdelity. The BLEU score is
the second lowest, which may be attributed to the diverse and
context-driven language typical of negotiation scenarios, such as
tradeoffs, choices, and persuasive dialogue. However, the BERT
F1 remains high, suggesting that generated MWPs successfully
retain the intent and instructional objectives behind negotiation
activities. These problems beneﬁt from semantic-aware eval-
uation, as they often require nonstandard sentence structures
to simulate real negotiation dynamics. Furthermore, the idea-
sharing MWPs exhibit a pattern like negotiation, relatively lower
BLEU-4, but high semantic consistency. The high BERT Recall
(0.941) indicates that generated ideas-sharing MWPs include
most of the key content from reference problems, even if the
expression is more open-ended. This reﬂects the inherently
ﬂexible and creative nature of idea-sharing tasks, where encour-
aging diverse student responses may lead to less rigid phrasing
but strong conceptual alignment. These results reinforce the
appropriateness of semantic-based evaluation methods for tasks
prioritizing meaning over form.
Besides the automatic evaluation, we also conducted hu-
man evaluation and LLM-based evaluation to triangulate the
quality assessment of the generated MWPs driving socializa-
tion across multiple dimensions, including authenticity and
linguistics, mathematics, personalization, and socialization.
This multiperspective approach ensures a more comprehensive
and reliable understanding of the quality of SocioMathLLM.
Table VII illustrates that human evaluators consistently rated
the MWPs highly on the authenticity dimension, with scores
ranging from 4.880 to 4.960, indicating that the tasks were
perceivedashighlyrelevantandengagingacrossallsocialization
competencies. LLM-based evaluations also produced relatively
high scores, although slightly lower scores were found for col-
laboration (4.560) and cooperation (4.360), suggesting a minor
underestimation of contextual engagement by LLM. In terms of
linguistic clarity and cultural appropriateness, both human and
LLM yielded high and closely aligned scores, with LLM ratings
slightly exceeding those of human evaluators in all categories
and most notably achieving perfect scores for cooperation, ne-
gotiation, and ideas-sharing. This high agreement demonstrates
that the LLM was effective in recognizing linguistic clarity and
culturally appropriate phrasing, aligning well with expert human
judgment. Together, these ﬁndings support the validity of using
LLM-based evaluation to assess the authenticity and linguistic
quality of MWPs.
In Table VIII, we found that both human and LLM showed
strong agreement on problem answerability, with all scores
ranging between 4.800 and 5.000. Notably, human evaluators
provided perfect scores for three of the four socialization com-
petencies, indicating that the problems were perceived as highly
solvableandclearlyframedinallcontexts. Forproblemstructure
and clarity, scores were consistently high, with LLM ratings
slightly exceeding or matching human evaluations except for
ideas-sharing, where the LLM gave a noticeably lower score
(4.720) compared to the human score (4.960), possibly reﬂect-
ing a stricter interpretation of structural precision. Regarding
multiple solution strategies, human evaluators rated all MWPs
at the highest level, suggesting strong potential for open-ended
reasoning and ﬂexibility.
In contrast, the LLM produced slightly lower scores across
all categories, most notably for collaboration (4.600). This
gap suggests that while the model recognizes varied solu-
tion paths, it may be slightly conservative in identifying tasks
that allow for diverse strategies. Overall, the high level of
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 10 -->
280
IEEE TRANSACTIONS ON LEARNING TECHNOLOGIES, VOL. 19, 2026
Fig. 5.
Comparison of MWP driving socialization with and without our proposed approach.
TABLE VIII
AVERAGE AUTOMATIC EVALUATION SCORES AND INTERRATER RELIABILITY SCORES FOR DIFFERENT SOCIALIZATION COMPETENCIES BY HUMAN EVALUATOR AND
LLM, CONSIDERING THE MATHEMATICS ASPECT
consistency across most ratings reinforces the LLM’s utility
as an evaluative tool, while highlighting subtle differences
in how humans and AI perceive openness and structure in
problem-solving design. In addition, Human and LLM ratings
for the number of solution steps showed strong alignment, with
nearly identical scores across all socialization competencies
(ranging from 4.84 to 5.00), indicating that the LLM was
highly accurate in assessing whether the problems required a
suitable level of procedural complexity. However, some diver-
gence appeared in the evaluation of cognitive demand. While
both human and LLM ratings were generally high, the LLM
tended to assign slightly higher scores, particularly in nego-
tiation and ideas-sharing MWPs. This suggests that the LLM
may tend to slightly overestimate the cognitive challenge posed
by certain tasks, especially in open-ended or idea-generating
contexts.
Furthermore, Table IX reveals important insights into how
effectivelytheMWPspromotesocializationthroughbothhuman
and LLM perspectives across seven key criteria. On average,
human evaluators provided higher ratings than the LLM for
how well the MWPs supported socialization (e.g., collaboration,
cooperation, negotiation, and idea-sharing). This suggests that
the LLM might not be as capable as humans in recognizing or
interpreting the subtle aspects of how social interaction happens
in a learning task. For instance, humans may better understand
whether the MWPs encourage meaningful conversation, mutual
support, shared goals, or idea exchange, while the LLM may
miss or underscore these. These are things humans naturally
perceive, but which are harder for LLM to assess accurately.
Humans see more social value in the tasks than the LLM
does, likely because human evaluators can better detect the
complex interpersonal elements that the LLM still struggles
to fully understand. Furthermore, collaboration MWPs receive
the highest scores from both humans and the LLM, suggesting
that MWPs designed for collaboration most effectively promote
socialization. Ideas-sharing MWPs also received high scores,
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 11 -->
HWANG AND UTAMI: SOCIOMATHLLM: A MULTIMODAL LLM FRAMEWORK FOR GENERATING AUTHENTIC MWP DRIVING SOCIALIZATION
281
TABLE IX
AVERAGE AUTOMATIC EVALUATION SCORES AND INTERRATER RELIABILITY SCORES FOR DIFFERENT SOCIALIZATION COMPETENCIES BY HUMAN EVALUATOR AND
LLM, CONSIDERING THE SOCIALIZATION ASPECT
TABLE X
AVERAGE AUTOMATIC EVALUATION SCORES AND INTERRATER RELIABILITY SCORES FOR DIFFERENT SOCIALIZATION COMPETENCIES BY HUMAN EVALUATOR AND
LLM, CONSIDERING THE PERSONALIZATION ASPECT
particularly in group size and social interdependency, indicating
that they can foster active participation and mutual reliance.
On the other hand, negotiation MWPs, while strong in human
evaluations, show lower LLM scores in aspects such as social
frequency and social interdependency, implying challenges in
automatic recognition of negotiation dynamics.
In summary, MWPs designed for collaboration are the most
effective in fostering rich social interactions, followed by ideas-
sharing. Negotiation and cooperation may be less prominent in
driving high-quality and frequent social exchanges, particularly
from the LLM’s perspective. The gap between human and LLM
scores indicates that while humans perceive the MWPs to be
socially engaging, the LLM may underrepresent subtle elements
of social interaction. This ﬁnding aligns with the study by Chan
et al. [10] stating that AI remains constrained in its ability to
stimulate constructive discussions, promote open-minded per-
spectives, and manage conﬂict resolution.
C. RQ3. Can the Proposed SocioMathLLM Create MWPs
Driving Socialization That Align With the Speciﬁc Group
Background Information??
Table X lists personalization evaluation results, which means
how well the generated MWPs driving socialization align with
group-speciﬁc background information. We found that the
proposed model can create MWPs driving socialization that
are relatable to the speciﬁc group background information,
as evidenced by high interrater reliability scores (ICC >
0.75) for scope personalization across all four socialization
competencies. These values demonstrate that the proposed
model is consistently capable of generating MWPs that human
evaluators agree are relevant and meaningful to the targeted
learners’ diverse contexts in one group as a critical aspect of
personalized learning design. However, we obtained moderate
interraterreliabilityscores(intherange0.551–0.714),indicating
moderate to substantial agreement between human evaluators
and the LLM in assessing whether the language complexity
level of the generated by MWPs matches the learners’ reading
or comprehension level. The relatively higher score for
negotiation (0.714) may indicate that the model generates more
appropriate or readable language in negotiation-based tasks.
However, moderate consistency in collaboration, cooperation,
and ideas-sharing MWPs may reﬂect that the model sometimes
produces vocabulary or sentence structures that are too complex
or inconsistent with the learners’ actual abilities. Furthermore,
the proposed model performs well in adjusting math difﬁculty,
although some variations in agreement suggest room for
improvement, especially in idea-sharing MWPs.
In summary, the proposed model can create MWPs that drive
socialization and are relatable to speciﬁc group background
information, particularly in terms of scope personalization,
with high interrater reliability scores across all socialization
competencies. However, while there is reasonable alignment
between human and LLM evaluations regarding linguistic and
mathematical complexity, the lower interrater reliability scores
in those two areas, especially linguistic complexity, indicate
areas needing reﬁnement. It is important to provide the model
with clearer reading comprehension status and mathematical
processing information of the group.
VI. THREATS TO VALIDITY AND LIMITATIONS
Despite the promising results, this study is subject to several
limitations that should be considered when interpreting the
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 12 -->
282
IEEE TRANSACTIONS ON LEARNING TECHNOLOGIES, VOL. 19, 2026
TABLE XI
DEVELOPED CRITERIA USED TO GENERATE AND EVALUATE THE SOCIAL COGNITIVE ASPECT OF MWPS
ﬁndings.
First,
socialization
competencies
such
as
collaboration,
cooperation,
negotiation,
and
idea-sharing
are
complex
and
multifaceted
constructs.
While
the
evaluation rubric was carefully designed to capture these
dimensions,
it
may
not
fully
represent
all
aspects
of
students’
social
interactions.
In
addition,
rubric-based
assessments inherently involve subjective judgment, which
may introduce measurement bias despite consistency checks.
Second, SocioMathLLM relies on the quality of input data,
including group background information, multimodal authentic
contextual information, and prompt speciﬁcations. Inaccurate or
incomplete inputs may affect the relevance and effectiveness of
the generated MWPs driving socialization. In addition, despite
strong generative capabilities, general LLM tools exhibit
inherent limitations in generating MWPs that meaningfully
promote student socialization. These models are primarily
optimized for linguistic coherence and content plausibility
rather than pedagogically grounded social-interaction goals,
which often results in MWPs that emphasize individual problem
solving over authentic group dynamics. Moreover, they lack
an explicit understanding of classroom social structures,
learner roles, and interactional dependencies. Finally, this
study is limited to MWPs in the domain of 2-D geometry,
which may restrict the generalizability of the ﬁndings to other
mathematical topics. The framework was also evaluated using
a single LLM based on GPT-4o. The study does not include
cross-model validation with open-source LLMs, such as Llama
4 or Mistral, which may exhibit different generative behaviors,
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 13 -->
HWANG AND UTAMI: SOCIOMATHLLM: A MULTIMODAL LLM FRAMEWORK FOR GENERATING AUTHENTIC MWP DRIVING SOCIALIZATION
283
reasoning patterns, or contextual sensitivity. Consequently,
the generalizability of the framework across different model
architectures and training paradigms remains to be examined
in future research. In addition, the human evaluation primarily
relied on expert judgment, without direct validation from
students’ learning experiences or outcomes. Future studies
should
extend
the
framework
to
broader
domains
and
incorporatestudent-centeredevaluationsandaquasi-experiment
to better assess its educational impact. In future work, we plan to
extend this research by ﬁne-tuning or training domain-adapted
LLMs and by evaluating the framework using powerful
open-source multimodal LLMs, such as Llama 4 or Qwen3.5,
tobettersupportthegeneralizationofourproposedframeworkin
science education contexts, particularly in the mathematics area.
VII. CONCLUSION
This study proposed and validated a prompt engineering
framework called SocioMathLLM for generating MWPs that
integrate mathematics socialization objectives. Speciﬁcally, the
framework was designed to foster four distinct socialization
competencies, such as collaboration, cooperation, negotiation,
and idea-sharing through three interconnected modules: contex-
tualization, personalization, and socialization.
The contextualization module ensured authenticity and rele-
vance by embedding real-world scenarios, multimodal represen-
tations, and measurement data related to 2-D geometry into the
MWPs. This design grounded abstract mathematical concepts in
familiar and meaningful contexts for students. The personaliza-
tion module further tailored the tasks by incorporating learner
proﬁles, including cognitive, socio-economic, and demographic
factors, and employed an evaluation process to reﬁne problem
quality and educational alignment. Finally, the socialization
module transformed personalized MWPs into social interaction-
oriented tasks by embedding explicit socialization criteria and
instructional cues, thereby guiding students toward meaningful
group discourse and cooperative problem-solving.
Furthermore, this study demonstrated that the proposed So-
cioMathLLM framework substantially improves the quality
of LLM-generated MWPs compared to zero-shot prompting.
Across both automatic metrics and LLM-based evaluations, our
methodconsistentlyoutperformedthezero-shotresultinauthen-
ticity, mathematics aspect, personalization, and socialization.
Automatic evaluation showed signiﬁcant improvements, with
BLEU increasing from 0.002 to 0.408 and BERT-based F1 rising
from 0.817 to 0.925, indicating that the generated MWPs were
both more semantically accurate and more contextually relevant.
This ﬁnding was further supported by additional automatic eval-
uation metrics, including METEOR, ROUGE-L, and BLEURT.
Beyond surface-level quality, the evaluation further revealed
that SocioMathLLM produces problems that are richer in
linguistic variety, mathematically more challenging, and better
tailored to students’ proﬁles in one group. Importantly, the
framework embeds explicit social interaction hints, supporting
collaborative discourse, shared responsibility, and negotiation
among learners, where those dimensions are commonly absent
in zero-shot MWPs. The integration of contextualization, per-
sonalization, and socialization modules enabled the generation
oftasksthatarenotonlymathematicallysoundbutalsopedagog-
ically aligned with mathematics collaborative learning practices.
Automatic evaluations showed substantial improvements in
both surface-level and semantic quality, while human- and
LLM-based evaluations further validated the framework’s ef-
fectiveness across multiple dimensions. Human evaluators rated
the MWPs highly in authenticity, linguistic clarity, cultural
appropriateness, answerability, and openness to multiple so-
lution strategies, conﬁrming that the problems were engaging,
contextually relevant, and supportive of higher order thinking.
LLM-based evaluations aligned closely with human judgments,
particularly in authenticity, linguistic quality, and problem struc-
ture, although the model occasionally underestimated contextual
engagement or solution diversity. These ﬁndings reinforce both
thereliabilityoftheframeworkinproducinghigh-qualityMWPs
for driving socialization and the utility of LLMs as complemen-
tary evaluation tools.
In conclusion, this study advances AI-supported mathematics
education by presenting a technically grounded LLM-based
framework for generating MWPs that explicitly promote socio-
interactional learning in collaborative settings. By formalizing
pedagogicalandsocializationprinciplesintoastructuredprompt
design, integrating authenticity, linguistic, mathematical, and
socialization criteria, and incorporating authentic multimodal
contexts and group background information, the proposed ap-
proach moves beyond conventional MWP generation focused on
individual cognition or content difﬁculty. The comprehensive
evaluation combining automatic metrics, human expert judg-
ment, and LLM-based assessment demonstrates the robustness
and educational relevance of the framework. Positioned as an
educational design study with technical signiﬁcance, this work
contributes a reusable and model-agnostic approach for align-
ing LLM-based problem generation with collaborative learning
objectives, offering meaningful implications for the design of
future learning technologies.
REFERENCES
[1] W. Qin, X. Wang, Z. Hu, L. Wang, Y. Lan, and R. Hong, “Math word prob-
lem generation via disentangled memory retrieval,” ACM Trans. Knowl.
Discov. Data, vol. 18, no. 5, pp. 1–21, Mar. 2024, doi: 10.1145/3639569.
[2] G. Kai, “Bidirectional training for generating math word problems us-
ing pre-trained model and prompt,” in Proc. 20th Int. Comput. Conf.
Wavelet Act. Media Technol. Inf. Process., 2023, pp. 1–6, doi: 10.1109/IC-
CWAMTIP60502.2023.10387053.
[3] G. Kurdi, J. Leo, B. Parsia, U. Sattler, and S. Al-Emari, “A system-
atic review of automatic question generation for educational purposes,”
Int. J. Artif. Intell. Educ., vol. 30, no. 1, pp. 121–204, Mar. 2020, doi:
10.1007/s40593-019-00186-y.
[4] L.Verschaffel,S.Schukajlow,J.Star,andW.VanDooren,“Wordproblems
in mathematics education: A survey,” ZDM - Math. Educ., vol. 52, no. 1,
pp. 1–16, Apr. 2020, doi: 10.1007/s11858-020-01130-4.
[5] Q. Wu, Q. Zhang, and X. Huang, “Automatic math word problem gen-
eration with topic-expression co-attention mechanism and reinforcement
learning,” IEEE/ACM Trans. Audio Speech Lang. Process., vol. 30,
pp. 1061–1072, 2022, doi: 10.1109/TASLP.2022.3155284.
[6] W.Y.HwangandI.Q.Utami,“Contextualizedandpersonalizedmathword
problem generation using GPT and authentic contextual recognition,”
in Proc. 12th Int. Conf. Inf. Educ. Technol., 2024, pp. 177–181, doi:
10.1109/ICIET60671.2024.10542742.
[7] W. Y. Hwang and I. Q. Utami, “Using GPT and authentic contex-
tual recognition to generate math word problems with difﬁculty lev-
els,” Educ. Inf. Technol., vol. 29, no. 13, pp. 1–29, Sep. 2024, doi:
10.1007/s10639-024-12537-x.
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 14 -->
284
IEEE TRANSACTIONS ON LEARNING TECHNOLOGIES, VOL. 19, 2026
[8] I. Q. Utami, W. Y. Hwang, and U. Hariyanti, “Contextualized and per-
sonalized math word problem generation in authentic contexts using gen-
erative pre-trained transformer and its inﬂuences on geometry learning,”
J. Educ. Comput. Res., vol. 62, no. 6, pp. 1604–1639, Oct. 2024, doi:
10.1177/07356331241249225.
[9] Y. S. Kıyak and E. Emekli, “ChatGPT prompts for generating multiple-
choice questions in medical education and evidence on their validity: A
literature review,” Postgraduate Med. J., vol. 100, no. 1189, pp. 858–865,
Nov. 2024, doi: 10.1093/postmj/qgae065.
[10] P. S. Bhullar, M. Joshi, and R. Chugh, “ChatGPT in higher educa-
tion - A synthesis of the literature and a future research agenda,”
Educ. Inf. Technol., vol. 29, no. 16, pp. 21501–21522, Nov. 2024, doi:
10.1007/s10639-024-12723-x.
[11] H. Crompton and D. Burke, “The educational affordances and challenges
of ChatGPT: State of the ﬁeld,” TechTrends, vol. 68, no. 2, pp. 380–392,
Mar. 2024, doi: 10.1007/s11528-024-00939-0.
[12] J. Han, S. Yeo, E. Kim, S. Hwang, and J. Cai, “A systematic review of
literature on mathematical problem posing in Korea,” Korean Soc. Educ.
Stud. Math. - J. Educ. Res. Math., vol. 33, no. 3, pp. 607–637, Aug. 2023,
doi: 10.29275/jerm.2023.33.3.607.
[13] J. B. Jaffe and D. J. Bolger, “Cognitive processes, linguistic factors,
and arithmetic word problem success: A review of behavioral stud-
ies,” Educ. Psychol. Rev., vol. 35, no. 4, Dec. 2023, Art. no. 105, doi:
10.1007/s10648-023-09821-6.
[14] K. Das, “Realistic mathematics & Vygotsky’s theories in mathematics
education,” Shanlax Int. J. Educ., vol. 9, no. 1, pp. 104–108, Dec. 2020,
doi: 10.34293/education.v9i1.3346.
[15] D. F. Steele, “Using sociocultural theory to teach mathematics: A Vygot-
skianperspective,”Sch.Sci.Math.,vol.101,no.8,pp. 404–416,Dec.2001,
doi: 10.1111/j.1949-8594.2001.tb17876.x.
[16] K.
Montiegel,
“Peer
socialization
in
an
oral
preschool
class-
room,”
Lang.
Commun.,
vol.
89,
pp. 63–77,
Mar.
2023,
doi:
10.1016/j.langcom.2023.01.001.
[17] Y. Zhu, “Language socialization in the classroom: Collaborative learn-
ing model,” J. Educ. Educ. Res., vol. 4, pp. 140–142, 2023, doi:
10.54097/jeer.v4i3.11398.
[18] V. Titz-Mohácsi and K. Széll, “Attachment and socialization of sib-
lings in Hungarian residential care: An ethnographic study,” Child.
Youth
Serv.
Rev.,
vol.
174,
Jul.
2025,
Art.
no.
108346,
doi:
10.1016/j.childyouth.2025.108346.
[19] E. Aminifar, M. Malaki, U. Ryan, and H. Mesgarani, “A long-term shift
to include students’ ﬁrst language in the mathematics teaching practice:
Socialization events and learning opportunities,” Educ. Stud. Math.,
vol.
116,
no.
1,
pp. 113–135,
May
2024,
doi:
10.1007/s10649-024-10307-7.
[20] R.
Abdu
and
B.
Schwarz,
“Split
up,
but
stay
together:
Col-
laboration
and
cooperation
in
mathematical
problem
solving,”
Instructional
Sci.,
vol.
48,
no.
3,
pp. 313–336,
Jun.
2020,
doi: 10.1007/s11251-020-09512-7.
[21] R. M. Gillies, “Cooperative learning: Review of research and practice,”
Australian J. Teacher Educ., vol. 41, no. 3, pp. 39–54, Jan. 2016, doi:
10.14221/ajte.2016v41n3.3.
[22] J. N. Moschkovich, “Language and learning mathematics: A socio-
cultural approach to academic literacy in mathematics,” in Proc. 14th
Int. Congr. Math. Educ., II, Invited Lectures, 2024, pp. 459–472, doi:
10.1142/9789811287183_0031.
[23] J. Yang, “The characteristics of mathematical communication in sec-
ondary school students’ collaborative problem solving,” in Students’
Collaborative Problem Solving in Mathematics Classrooms: An empir-
ical Study. Berlin, Germany: Springer-Verlag, 2024, pp. 127–157, doi:
10.1007/978-981-99-7386-6_6.
[24] B. P. Uyen, D. H. Tong, and N. T. B. Tram, “Developing mathematical
communication skills for students in grade 8 in teaching congruent triangle
topics,” Eur. J. Educ. Res., vol. 10, no. 3, pp. 1287–1302, 2021, doi:
10.12973/eu-jer.10.3.1287.
[25] C. W. Midgett and S. K. Eddins, “NCTM’s principles and standards for
school mathematics: Implications for administrators,” NASSP Bulletin,
vol. 85, no. 623, pp. 35–42, doi: 10.1177/019263650108562305.
[26] K. G. Wilkins, B. L. Bernstein, and J. M. Bekki, “Measuring communi-
cation skills: The STEM interpersonal communication skills assessment
battery,” J. Eng. Educ., vol. 104, no. 4, pp. 433–453, Oct. 2015, doi:
10.1002/jee.20100.
[27] E. L. Usher, “Sources of middle school students? self-efﬁcacy in math-
ematics: A qualitative investigation,” Am. Educ. Res. J., vol. 46, no. 1,
pp. 275–314, 2009, doi: 10.3102/0002831208324517.
[28] W. Lim, H. Yoon, Y. Bae, and O. N. Kwon, “The development of so-
ciomathematical norms in the transition to tertiary exam-oriented individu-
alistic mathematics education in an East Asian context,” Educ. Stud. Math.,
vol. 113, no. 1, pp. 57–78, May 2023, doi: 10.1007/s10649-022-10203-y.
[29] A. R. Davis, “The mathematics socialization experiences of racially and
ethnically diverse pre-service early childhood teachers,” J. Math. Educ.,
vol. 14, no. 2, pp. 64–80, Nov. 2021, doi: 10.26711/007577152790074.
[30] R. Barwell, “Learning mathematics in a second language: Language
positive and language neutral classrooms,” J. Res. Math. Educ., vol. 51,
no. 2, pp. 150–178, 2020, doi: 10.5951/jresematheduc-2020-0018.
[31] E. N. Walker, “The importance of communities for mathematics learning
and socialization 1,” 2016. [Online]. Available: http://education.gsu.edu/
JUME
[32] N. Mulla and P. Gharpure, “Automatic question generation: A review of
methodologies, datasets, evaluation metrics, and applications,” Prog. Artif.
Intell., vol. 12, no. 1, pp. 1–32, 2023, doi: 10.1007/s13748-023-00295-9.
[33] S. Al Faraby, A. Adiwijaya, and A. Romadhony, “Review on neural
question generation for education purposes,” Int. J. Artif. Intell. Educ., vol.
34, no. 3, pp. 1008–1045, Sep. 2024, doi: 10.1007/s40593-023-00374-x.
[34] X. Kang, Z. Wang, X. Jin, W. Wang, K. Huang, and Q. Wang, “Template-
driven LLM-paraphrased framework for tabular math word problem gener-
ation,” in Proc. AAAI Conf. Artif. Intell., vol. 39, no. 23, pp. 24303–24311,
2025, doi: 10.1609/aaai.v39i23.34607.
[35] T. Zhao, C. Chai, J. Liu, G. Li, J. Feng, and Z. Liu, “A topic-aware data
generation framework for math word problems,” in (Lecture Notes in Com-
puter Science, including Subseries Lecture Notes in Artiﬁcial Intelligence
and Lecture Notes in Bioinformatics). Berlin, Germany: Springer-Verlag,
2023, pp. 286–302, doi: 10.1007/978-3-031-30678-5_22.
[36] J. M. Lodge, K. Thompson, and L. Corrin, “Mapping out a research agenda
for generative artiﬁcial intelligence in tertiary education,” in Australas. J.
Educ. Technol., vol. 39, no. 1, pp. 1–8, 2023, doi: 10.14742/ajet.8695.
[37] E. Kasneci et al., “ChatGPT for good? On opportunities and challenges of
large language models for education,” Learn. Individual Differences, vol.
103, 2023, Art. no. 102274, doi: 10.1016/j.lindif.2023.102274.
[38] E. Bonner, R. Lege, and E. Frazier, “Large language model-based arti-
ﬁcial intelligence in the language classroom: Practical ideas for teach-
ing,” Teach. English Technol., vol. 2023, no. 1, pp. 23–41, 2023, doi:
10.56297/bkam1691/wieo1749.
[39] O. Topsakal and E. Topsakal, “Framework for a foreign language teaching
software for children utilizing AR, voicebots and ChatGPT (large lan-
guage models),” J. Cogn. Syst., vol. 7, no. 2, pp. 33–38, Dec. 2022, doi:
10.52876/jcs.1227392.
[40] X. Zhai, “ChatGPT user experience: Implications for education,” 2022.
[Online]. Available: https://orcid.org/0000-0003-4519-1931
[41] R. Abdelghani et al., “GPT-3-driven pedagogical agents to train children’s
curious question-asking skills,” Int. J. Artif. Intell. Educ., vol. 34, no. 2,
pp. 483–518, 2024, doi: 10.1007/s40593-023-00340-7.
[42] K. Norberg et al., “Rewriting math word problems with large language
models,” 2023. [Online]. Available: http://ceur-ws.org
[43] Y. Qian, “Prompt engineering in education: A systematic review of ap-
proaches and educational applications,” J. Educ. Comput. Res., vol. 63,
no. 7/8, pp. 1782–1818, Dec. 2025, doi: 10.1177/07356331251365189.
[44] B. Chen, Z. Zhang, N. Langrené, and S. Zhu, “Unleashing the potential
of prompt engineering for large language models,” Patterns, vol. 6, no. 6,
Jun. 2025, Art. no. 101260, doi: 10.1016/j.patter.2025.101260.
[45] W. Wang, V. W. Zheng, H. Yu, and C. Miao, “A survey of zero-shot
learning: Settings, methods, and applications,” ACM Trans. Intell. Syst.
Technol., vol. 10, no. 2, pp. 1–37, Jan. 2019, doi: 10.1145/3293318.
[46] T.
B.
Brown
et
al.,
“Language
models
are
few-shot
learn-
ers,”
Adv.
Neural
Inf.
Process.
Syst.,
vol.
33,
pp. 1877–1901,
2020.
[Online].
Available:
https://papers.nips.cc/paper/2020/hash/
1457c0d6bfcb4967418bfb8ac142f64a-Abstract.html
[47] M. Lewis et al., “BART: Denoising sequence-to-sequence pre-training for
natural language generation, translation, and comprehension,” in Proc.
58th Annu. Meeting Assoc. Comput. Linguistics, 2020, pp. 7871–7880,
doi: 10.18653/v1/2020.acl-main.703.
[48] J. Liu et al., “Generated knowledge prompting for commonsense
reasoning,”
in
Proc.
60th
Annu.
Meeting
Assoc.
Comput.
Lin-
guistics, Dublin, Ireland, vol. 1, May 2022, pp. 3154–3169, doi:
10.18653/v1/2022.acllong.225.
[49] J. Wei et al., “Chain-of-thought prompting elicits reasoning in large
language models,” in Proc. 36th Int. Conf. Neural Inf. Proc. Syst., New
Orleans, LA, USA, 2023, pp. 1–14.
[50] X. Wang et al., “Self-consistency improves chain of thought reasoning in
language models,” 2023, arXiv:2203.11171.
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

---

<!-- Page 15 -->
HWANG AND UTAMI: SOCIOMATHLLM: A MULTIMODAL LLM FRAMEWORK FOR GENERATING AUTHENTIC MWP DRIVING SOCIALIZATION
285
[51] S. Yao et al., “Tree of thoughts: Deliberate problem solving with
large language models,” in Proc. 37th Int. Conf. Neural Inf. Pro-
cess. Syst., Red Hook, NY, USA Curran Associates Inc. 2023,
pp. 11809–11822.
[52] Z. Li, B. Peng, P. He, M. Galley, J. Gao, and X. Yan, “Guiding large
language models via directional stimulus prompting,” in Proc. 37th Int.
Conf. Neural Inf. Process. Syst., Red Hook, NY, USA: Curran Associates
Inc., 2023, pp. 62630–62656.
[53] N. Klang, N. Karlsson, W. Kilborn, P. Eriksson, and M. Karlberg, “Math-
ematical problem-solving through cooperative learning—The importance
of peer acceptance and friendships,” Front. Educ., vol. 6, 2021, Art. no.
710296, doi: 10.3389/feduc.2021.710296.
[54] G. Williams, “Collaborative problem solving in mathematics: The nature
andfunctionoftaskcomplexity,”2000.[Online].Available:https://www2.
merga.net.au/documents/RP_Williams_2000.pdf
[55] L. A. Guerrero, R. Alarcdn, C. Collazos, J. A. Pino, and D. A. Fuller,
“Evaluating cooperation in group work,” in Proc. 6th Int. Workshop
Groupware.,
Madeira,
Portugal,
2000,
pp.
28–35,
doi:
0.1109/CRIWG.2000.885152.
[56] B. B. Schwarz, O. Swidan, N. Prusak, and A. Palatnik, “Collaborative
learning in mathematics classrooms: Can teachers understand progress of
concurrent collaborating groups?,” Comput. Educ., vol. 165, May 2021,
Art. no. 104151, doi: 10.1016/j.compedu.2021.104151.
[57] G. Krummheuer, “Negotiation, argumentation and participation: Three
basic concepts referring to everyday procedures in teaching and learning
situations in mathematics classes,” Theory Pract., vol. 62, no. 1, pp. 70–78,
2023, doi: 10.1080/00405841.2022.2135901.
[58] J. Yang, “The characteristics of mathematical communication in sec-
ondary school students’ collaborative problem solving,” in Students’
Collaborative Problem Solving in Mathematics Classrooms: An Empir-
ical Study. Berlin, Germany: Springer-Verlag, 2024, pp. 127–157, doi:
10.1007/978-981-99-7386-6_6.
Wu-Yuin Hwang received his Ph.D. in computer sci-
ence from National Tsing Hua University of Taiwan,
Taiwan, China, in 1997.
He is a Professor afﬁliated with both the Depart-
ment of Computer Science and Information Engi-
neering, College of Science and Engineering, Na-
tionalDongHwaUniversity,Hualien,Taiwan,andthe
Institute of Network Learning Technology, National
Central University, Taoyuan, Taiwan. His current re-
search interests include the integration of IOT, AI, and
multimediasensorsofmobiledevicesforlearningand
interactionsamonghumansandallthingsinARcontexts,suchassmartbuildings
and campuses.
Dr. Hwang was a recipient of the Outstanding Research Award from the
Ministry of Science and Technology, Taiwan, in 2021. He is also ranked in
the top seven scholars of the world in terms of high-quality journal publication
performance of instructional design and technology.
Ika Qutsiati Utami received the B.S. degree in in-
formation systems from the Faculty of Computer
Science, Brawijaya University, Malang, Indonesia,
in 2016, and the M.S. and Ph.D. degrees from the
Graduate Institute of Network Learning Technology,
College of Electrical Engineering and Computer Sci-
ence, National Central University, ROC, Taiwan, in
2018 and 2026, respectively.
She is a Lecturer with the Data Science Tech-
nology Study Program, under the Faculty of Ad-
vanced Technology and Multidiscipline, Universitas
Airlangga, Surabaya, Indonesia. Her research interests include the areas of
human–computer interaction, AI/ML for future education, and educational data
science.
Authorized licensed use limited to: Universitas Airlangga. Downloaded on May 04,2026 at 03:23:10 UTC from IEEE Xplore.  Restrictions apply.

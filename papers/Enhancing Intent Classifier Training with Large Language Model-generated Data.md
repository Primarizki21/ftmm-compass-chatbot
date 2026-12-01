---
title: "Enhancing Intent Classifier Training with Large Language Model-generated Data"
source_file: "Enhancing Intent Classifier Training with Large Language Model-generated Data.pdf"
pages: 23
author: "Unknown"
extraction_engine: "PyMuPDF (fitz) + Tesseract OCR Fallback"
---

# Enhancing Intent Classifier Training with Large Language Model-generated Data

## Executive Metadata & Abstract
- **File Source**: `Enhancing Intent Classifier Training with Large Language Model-generated Data.pdf`
- **Total Pages**: 23
- **Author(s)**: Unknown

### Abstract
Intent classification is essential in Natural Language Processing, serving applications like virtual assistants and customer service by categorizing user inputs into predefined classes. Despite its importance, the effectiveness of intent classifiers is often con­ strained by the scarcity of labeled data, as acquiring substantial, annotated datasets is costly and impractical. Data augmentation addresses this by expanding datasets with modified or synthetic examples, a common practice in computer vision but more complex in NLP due to the discrete nature of language. Traditional NLP data augmentation methods have been explored but exhibit limitations. This paper investigates the use of Large Language Models for generating labeled data to enhance intent classification. We explore whether LLM- generated data can effectively augment training sets, compar­ ing its impact on intent classifier performance against tradi­ tional augmentation methods. Our study reveals that LLMs can generate diverse and realistic data, potentially improving classi­ fier accuracy in low-data scenarios, thereby providing valuable insights into leveraging generative AI for NLP tasks in real-world applications.

## Structural Content (Page-by-Page Extraction)

<!-- Page 1 -->
Applied Artiﬁcial Intelligence
An International Journal
ISSN: 0883-9514 (Print) 1087-6545 (Online) Journal homepage: www.tandfonline.com/journals/uaai20
Enhancing Intent Classiﬁer Training with Large
Language Model-generated Data
Alberto Benayas, Sicilia Miguel-Ángel & Marçal Mora-Cantallops
To cite this article: Alberto Benayas, Sicilia Miguel-Ángel & Marçal Mora-Cantallops (2024)
Enhancing Intent Classiﬁer Training with Large Language Model-generated Data, Applied
Artiﬁcial Intelligence, 38:1, 2414483, DOI: 10.1080/08839514.2024.2414483
To link to this article:  https://doi.org/10.1080/08839514.2024.2414483
© 2024 The Author(s). Published with
license by Taylor & Francis Group, LLC.
View supplementary material 
Published online: 13 Oct 2024.
Submit your article to this journal 
Article views: 2414
View related articles 
View Crossmark data
Citing articles: 4 View citing articles 
Full Terms & Conditions of access and use can be found at
https://www.tandfonline.com/action/journalInformation?journalCode=uaai20

---

<!-- Page 2 -->
Enhancing Intent Classifier Training with Large Language 
Model-generated Data
Alberto Benayas, Sicilia Miguel-Ángel
, and Marçal Mora-Cantallops
Computer Science, University of Alcalá, Alcalá de Henares, Spain
ABSTRACT
Intent classification is essential in Natural Language Processing, 
serving applications like virtual assistants and customer service 
by categorizing user inputs into predefined classes. Despite its 
importance, the effectiveness of intent classifiers is often con­
strained by the scarcity of labeled data, as acquiring substantial, 
annotated datasets is costly and impractical. Data augmentation 
addresses this by expanding datasets with modified or synthetic 
examples, a common practice in computer vision but more 
complex in NLP due to the discrete nature of language. 
Traditional NLP data augmentation methods have been 
explored but exhibit limitations. This paper investigates the 
use of Large Language Models for generating labeled data to 
enhance intent classification. We explore whether LLM- 
generated data can effectively augment training sets, compar­
ing its impact on intent classifier performance against tradi­
tional augmentation methods. Our study reveals that LLMs can 
generate diverse and realistic data, potentially improving classi­
fier accuracy in low-data scenarios, thereby providing valuable 
insights into leveraging generative AI for NLP tasks in real-world 
applications.
ARTICLE HISTORY 
Received 24 June 2024  
Revised 27 September 2024  
Accepted 29 September 2024  
Introduction
Intent classification is a fundamental task in Natural Language 
Processing (NLP) that involves determining the underlying purpose or 
goal behind a given piece of text, with applications ranging from virtual 
assistants to customer service (Weld et al. 2021). In the context of 
human-computer interaction, this task seeks to understand the intention 
expressed in a user’s input, typically in the form of natural language, 
and categorize it into predefined classes or categories. The goal is to 
identify the specific action or information the user is seeking, enabling 
the system to appropriately respond or take relevant actions. For exam­
ple, in a chatbot system, intent classification is crucial for understanding 
user queries and directing them to the appropriate response. By 
CONTACT Alberto Benayas 
alberto.benayas@edu.uah.es 
Computer Science, University of Alcalá, Alcalá de 
Henares, Spain
Supplemental data for this article can be accessed online at https://doi.org/10.1080/08839514.2024.2414483
APPLIED ARTIFICIAL INTELLIGENCE                    
2024, VOL. 38, NO. 1, e2414483 (22 pages) 
https://doi.org/10.1080/08839514.2024.2414483
© 2024 The Author(s). Published with license by Taylor & Francis Group, LLC.  
This is an Open Access article distributed under the terms of the Creative Commons Attribution License (http://creativecommons.org/ 
licenses/by/4.0/), which permits unrestricted use, distribution, and reproduction in any medium, provided the original work is properly 
cited. The terms on which this article has been published allow the posting of the Accepted Manuscript in a repository by the author(s) 
or with their consent.

---

<!-- Page 3 -->
accurately classifying user intents, NLP systems can provide more effec­
tive and contextually relevant responses. However, training intent clas­
sifiers are often hampered by challenges such as limited labeled data 
availability and the high cost associated with human labelers. Real-world 
applications frequently encounter scenarios where the acquisition of 
a substantial amount of labeled data becomes impractical. While 
human labeling remains the gold standard for data accuracy, the asso­
ciated expense and limitations on labeling volume further exacerbate the 
challenge. Consequently, training an intent classifier, which typically 
demands 
a 
significant 
volume 
of 
labeled 
examples, 
becomes 
a formidable task.
Data augmentation involves employing techniques to enhance the volume 
of data by incorporating subtly modified versions of existing data or generat­
ing synthetic data derived from the existing dataset. This approach is particu­
larly valuable in addressing data scarcity instances where conventional deep 
learning methods may encounter limitations. Consequently, data augmenta­
tion has garnered significant attention and demand in recent times. While 
extensively utilized in computer vision, particularly with methods like flipping 
and rotation (Shorten and Khoshgoftaar 2019), it has also been extended to the 
domain of NLP (Feng et al. 2021; Li, Hou, and Che 2022). Unlike images, 
natural language exhibits a discrete nature, introducing unique challenges that 
render the adoption of data augmentation methods more intricate and rela­
tively underexplored within the realm of NLP. While existing methods have 
explored techniques such as synonym replacement (Zhang, Zhao, and LeCun  
2015; Kolomiyets, Bethard, and Marie-Francine 2011), word or character swap 
(Wei and Zou 2019), semantic replacement, and back translation (Sennrich, 
Barry, and Alexandra 2016), they fail to offer more semantic variety to the 
generated data (Jha, Lovering, and Pavlick 2020). This work explores the novel 
concept of utilizing the generative capabilities of LLMs to generate contex­
tually relevant textual data for enhancing the training set of intent classifiers, 
motivated by other promising works (Chowdhury and Chadha 2023; Parikh 
et al. 2023). LLMs, such as GPT-3 (Brown et al. 2020), LaMDA (Thoppilan 
et al. 2022), PaLM (Chowdhery et al. 2022), GPT-4 (OpenAI 2023) and 
LLaMA2 (Touvron et al. 2023) are trained on massive text corpora, and 
have demonstrated remarkable abilities to mimic human language by synthe­
sizing realistic and grammatically correct text. This property offers an intri­
guing potential: can LLMs be utilized to artificially generate labeled data and 
augment existing datasets to enhance the performance of intent classifiers, 
particularly in situations where natural data is scarce?
While the idea of using LLMs as data generators is enticing, several ques­
tions remain unexplored. Additionally, concerns linger about the potential 
drawbacks of using artificially generated data, such as introducing biases or 
inaccuracies present within the LLM itself.
e2414483-2
A. BENAYAS ET AL.

---

<!-- Page 4 -->
This work investigates the feasibility of employing LLMs for generating 
labeled data to train intent classifiers, particularly in scenarios with limited 
natural data. We explore the following questions:
●Can LLMs effectively generate realistic and diverse labeled data suitable 
for training intent classifiers in data-scarcity settings?
●Does training on LLM-generated data improve the performance of intent 
classifiers compared to traditional models trained on limited natural data?
●Is training on LLM-generated data more effective than training on aug­
mented data using traditional data augmentation methods?
By answering these questions, this study aims to shed light on the potential of 
LLMs as a source of labeled data for enhancing intent classification perfor­
mance, particularly in data-scarce scenarios. The findings could pave the way 
for innovative approaches to training Natural Language Understanding 
(NLU) models in challenging real-world applications.
The remainder of this paper is organized as follows. Section 2 overviews 
related work in intent classification and data augmentation using LLMs. 
Section 3 describes the methodology of the study, including the models 
used, experimental setup, datasets, and evaluation metrics. Section 4 presents 
the results of the experiments, comparing the performance of different 
approaches on the intent classification task. Section 5 discusses the findings 
and provides insights into the factors influencing the observed performance 
differences. Finally, Section 6 concludes the paper and outlines directions for 
future research.
Related Work
Intent Classification and Data Augmentation
In the realm of NLU, the development of effective intent classifiers is crucial 
for enabling machines to comprehend user inputs and respond appropriately. 
Over the years, this field has witnessed significant evolution, with researchers 
exploring various approaches to discover the list of intents from the available 
data (Benayas, Angel Sicilia, and Mora-Cantallops 2023; Chatterjee and 
Sengupta 2020; Shi et al. 2018), and to augment both accuracy and efficiency 
in the process of assigning a label to a given text (Benayas et al. 2021; Costello 
et al. 2018; Reimers and Gurevych 2019; Ren and Xue 2020). All these 
advancements are founded on the availability of enough high-quality training 
data, which is not always possible due to budgetary or resource constraints.
Data augmentation has emerged as a pivotal strategy in NLP to address the 
challenge of limited labeled datasets (Bayer, Kaufhold, and Reuter 2022; Feng 
et al. 2021; Li, Hou, and Che 2022). In NLP tasks such as intent classification, 
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-3

---

<!-- Page 5 -->
where the model needs to understand the underlying purpose or goal behind 
a text, the availability of diverse and representative training data is crucial for 
achieving robust performance. Traditional approaches often suffer from data 
scarcity, leading to models that may struggle to generalize to unseen examples. 
Data augmentation techniques aim to overcome this limitation by artificially 
expanding the training dataset and introducing variations in the input text to 
expose the model to a broader range of linguistic patterns. Various techniques 
are employed for data augmentation in NLP, each catering to different aspects 
of linguistic diversity. Paraphrasing, for instance, involves rephrasing sen­
tences while preserving their original meaning, thereby creating additional 
instances of the same semantic content. Back translation is another widely 
used technique, where the text is translated into a different language and then 
translated back into the original language. This introduces diversity and 
nuances that may not be present in the original text, and was used by 
(Sennrich, Barry, and Alexandra 2016) to train a machine translation model. 
Additionally, manipulations at the word embedding level, such as synonym 
replacement (Zhang, Zhao, and LeCun 2015; Kolomiyets, Bethard, and Marie- 
Francine 2011) or word or character shuffling (Wei and Zou 2019), contribute 
to creating augmented datasets with increased lexical variability. However, 
traditional data augmentation techniques have limitations, as shown in Jha, 
Lovering, and Pavlick (2020), where the authors suggest that in some scenarios 
data augmentation will provide little value to the training data as it just helps 
remove weak features but can’t learn stronger features. In Ravuri and Vinyals 
(2019), the authors trained a computer vision model on data generated by 
a GAN network and concluded that the performance is impacted.
Large Language Models for Data Augmentation
LLMs play a central role in contemporary NLP research. These models, such as 
GPT-3 (Brown et al. 2020), LaMDA (Thoppilan et al. 2022), PaLM 
(Chowdhery et al. 2022), GPT-4 (OpenAI 2023) or LLaMA2 (Touvron et al.  
2023), are pre-trained on massive datasets and exhibit the ability to generate 
coherent and contextually relevant text. These models learn probabilistic 
distributions over language, allowing them to have text-generation capabil­
ities, and enabling them to cast many traditional NLU tasks (Yang et al. 2023). 
The generation process of LLMs is heavily influenced by prompts input text 
that guides the generation. Understanding the importance of crafting effective 
prompts is essential in harnessing the full potential of LLMs for data genera­
tion tasks (Zamfirescu-Pereira et al. 2023). They can directly perform tasks in 
zero-shot or few-shot in-context learning manner and achieve strong perfor­
mance without the need for any supervised training (Kojima et al. 2022). Few- 
shot techniques involve designing a prompt with minimal examples of 
a particular task, and passing it to the LLM, enabling it to generalize to new, 
e2414483-4
A. BENAYAS ET AL.

---

<!-- Page 6 -->
unseen examples with only a few instances provided. Zero-shot takes this 
a step further by prompting a model to perform tasks it has never seen during 
training. Leveraging these approaches with LLMs enables effective adaptation 
to specific intent classification tasks with limited labeled data.
The application of LLMs for data augmentation has become a significant 
focus in recent research. By employing LLMs to generate diverse and contex­
tually relevant synthetic data, researchers aim to supplement limited training 
datasets for intent classification models. This approach not only enhances 
model performance but also reduces the dependency on large annotated 
datasets. In the work by Chowdhury and Chadha (2023), LLMs were employed 
to generate synthetic training data for the question-answering (QA) task. 
Their findings suggested that utilizing LLMs for data generation resulted in 
improved performance compared to conventional augmentation methods. 
Bartolo et al. (2021) focused on enhancing the robustness of a question- 
answering system through the incorporation of synthetic data, although the 
data itself was not generated using LLMs. In Parikh et al. (2023) the authors 
explored various techniques, including LLMs, to generate artificial data for the 
intent classification task. However, their study fell short of demonstrating 
superior performance when compared to alternative approaches, and the 
datasets used are proprietary. In the research conducted by Yu et al. (2023), 
a novel approach was proposed, wherein prompts were formulated using 
LLMs to generate data based on class attributes. Notably, this method required 
prior domain knowledge for effective implementation.
Methodology
Data scarcity presents a significant challenge in the development and deploy­
ment of machine learning models, particularly in NLP tasks where large 
amounts of annotated data are often required to achieve high performance. 
Data augmentation techniques are employed to artificially expand the training 
dataset to address this issue, thereby improving model robustness and general­
ization. In this chapter, we detail our approach to simulating a data scarcity 
scenario and generating augmented datasets using various methodologies and 
models.
Our methodology begins by creating a baseline dataset from a sample of the 
original data, representing a reduced version of the dataset to simulate scarcity. 
From this baseline, we generate artificial datasets of the same size as the 
original dataset, employing different augmentation techniques and models to 
introduce variability and richness. These techniques range from traditional 
methods to advanced generative models, each offering unique advantages in 
augmenting data. We include a non-scarcity scenario as a reference, where 
augmented data is added to the original dataset to assess its incremental value 
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-5

---

<!-- Page 7 -->
in such contexts. Additionally, we combine traditional augmentation techni­
ques with LLM-generated data to provide more data points and comparisons.
We focus on fine-tuning a BERT model with each artificially created dataset 
and systematically comparing the results. While we have also experimented 
with RoBERTa (Liu et al. 2019) or DistillBERT (Sanh et al. 2020), we focus 
only on the BERT results, as the performance patterns across the models were 
largely consistent. The choice of BERT as the benchmark model is due to its 
widespread industry usage and demonstrated effectiveness in fine-tuning 
scenarios for text classification tasks. Importantly, the scope of this work is 
not to compare different model architectures but rather to keep the model 
dimension fixed in order to concentrate on evaluating the impact of various 
data augmentation strategies.
This comparison provides valuable insights into the potential of different 
augmentation methods to mitigate the challenges of data scarcity and enhance 
model performance in NLP tasks.
Models and Methodologies Compared
As a baseline, we use a sample of the original dataset. This sample is obtained 
through a per-class random sampling technique to ensure that the diversity 
and distribution of classes are maintained. Each class in the dataset has at least 
one training sample to prevent any class from being excluded during training. 
This baseline serves as a reference point to evaluate the effectiveness of various 
data augmentation strategies. By maintaining a minimum of one sample per 
class, we ensure that our models are exposed to all classes during training, 
thereby preserving the essential structure and variety of the dataset. The 
sampling scenarios are 1, 3, and 5% of the data.
The generated baseline dataset is used as the seed to generate artificial 
datasets. In this work, we will compare a traditional augmentation methods 
based approach against generative LLMs.
Traditional Augmentation Methods
The first approach to generating an artificial dataset is combining traditional 
augmentation methods. The method used to generate every single training 
sample is randomly selected among the following methods:
●Synonym augmentation leverages WordNet, a lexical database for the 
English language, to replace words in the text with their synonyms. This 
method increases the variability of the training data without altering the 
original meaning. By using synonyms, we can generate multiple variants 
of the same sentence, which helps the model generalize better to unseen 
data.
e2414483-6
A. BENAYAS ET AL.

---

<!-- Page 8 -->
●Back translation involves translating a sentence from the source language 
to a target language and then translating it back to the source language. 
This process often results in paraphrased versions of the original sentence. 
Back translation is particularly effective for generating diverse and nat­
ural-sounding text augmentations, which can improve the robustness of 
the model.
●Contextual Word Embeddings Replacement BERT is used to replace 
words in the text with other contextually appropriate words. This method 
utilizes BERT’s deep understanding of language context to generate 
plausible and varied sentences. By replacing words within their context, 
this approach maintains the semantic integrity of the text while introdu­
cing variability, which aids in model training.
Traditional augmentation methods offer straightforward and interpretable 
ways to increase data variability. These methods are well-established and 
have been shown to improve model performance by providing a richer train­
ing set.
LLM Based Augmentation Methods
LLMs text generation capabilities make them inherently suitable for data 
augmentation tasks. The way to use them for generating artificial datasets is 
by following a few-shots approach, in which some examples of the class target 
class are provided in the prompt. The models selected in this work are 
LLaMA2 7B and ChatGPT 3.5.
LLaMA2 7B serves as a representation of the open-source family of LLMs. 
As the smallest variant within the LLaMA2 series, LLaMA2 7B is particularly 
significant for researchers who require high-performance language models 
without the need for extensive computational resources. Its design allows it to 
be efficiently operated on a single GPU, making advanced NLP capabilities 
more accessible to a broader range of users, including those with limited 
infrastructure. This characteristic positions LLaMA2 7B as a lower bound in 
the current LLM ecosystem, providing a baseline for evaluating the perfor­
mance and scalability of larger models within the same family. Despite its 
relatively smaller size, LLaMA2 7B maintains competitive performance in 
various NLP tasks, demonstrating the potential of compact, efficient models. 
Moreover, as part of the open-source community, LLaMA2 7B promotes 
transparency, reproducibility, and collaboration, enabling researchers to 
build upon and extend its capabilities.
ChatGPT 3.5 is a proprietary model that represents the state-of-the-art in 
large language models, epitomizing the advancements in privately developed 
AI technology. As a benchmark for commercial LLMs, ChatGPT utilizes 
extensive computational resources and advanced training techniques to deli­
ver exceptional performance in NLU and generation. ChatGPT’s widespread 
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-7

---

<!-- Page 9 -->
use across various applications and industries provides a substantial feedback 
loop, facilitating ongoing improvements and adaptations to real-world use 
cases. By including ChatGPT in this research, it serves as a reference point for 
comparing the efficacy and capabilities of open-source models like LLaMA2 
7B against the leading commercial solutions. This comparison underscores the 
trade-offs between accessibility and performance, highlighting how commer­
cial models can push the boundaries of what is possible in NLP.
Datasets
In this research, we utilized four datasets: ATIS dataset (Hemphill, Godfrey, 
and Doddington 1990), SNIPS dataset (Coucke et al. 2018), Banking dataset 
(Casanueva et al. 2020), and Massive dataset (FitzGerald et al. 2022). Each 
dataset serves a distinct purpose and has unique characteristics that contribute 
to the comprehensive assessment of the augmentation methods and models. 
A comprehensive overview of the datasets is provided in Table 1, summarizing 
key information for reference.
The ATIS dataset is one of the most widely used benchmarks for NLU, 
specifically in the domain of airline travel. It consists of audio recordings and 
corresponding transcriptions of user queries regarding airline information. 
These queries cover a broad range of topics such as flight schedules, airline 
services, and ticket prices. The key characteristics of the ATIS dataset include: 
Domain-Specific, focused on airline travel, making it highly specialized, with 
some class overlapping. Highly unbalanced, with more than 70% of the 
training data belonging to one single class. On the other hand, some classes 
have very little data.
The SNIPS dataset is designed to be a general-purpose benchmark for 
evaluating NLU across various domains. It includes user queries related to 
seven different intents, such as music, weather, and booking services. The 
dataset is characterized by having diverse intents, covering a wide range of 
domains, ensuring that models are tested on their ability to generalize across 
different types of queries. There is a clear semantic separation between classes. 
It is also a well-balanced dataset, with all classes having approximately the 
same size. On top of that, classes have more than 1000 sentences each.
The Banking dataset is a specialized dataset designed for intent detection 
and slot filling in the context of banking and finance. It includes user queries 
Table 1. Datasets used and their characteristics.
# Training
# Test
# Classes
Multidomain
SNIPS
13084
1400
7
Yes
ATIS
4455
1373
17
No
Banking
10003
3080
77
No
Massive
11514
2974
60
Yes
e2414483-8
A. BENAYAS ET AL.

---

<!-- Page 10 -->
related to various banking services, such as account management, transac­
tions, and customer support. This dataset focuses solely on the banking 
domain, providing detailed annotations related to financial services. It features 
a high number of classes with large overlapping in some cases.
The MASSIVE dataset is designed to evaluate the performance of NLU 
models across multiple languages and domains. It includes user queries in 51 
languages and covers a variety of domains such as e-commerce, entertainment, 
and social interactions, even though in this work only the English language 
data is used. The dataset is multidomain, and encompasses a wide range of 
domains, ensuring diverse and comprehensive testing scenarios. Finally, the 
dataset has a large number of classes.
These datasets collectively provide a diverse and comprehensive benchmark 
for assessing the performance of different augmentation methods and models, 
across different domains. Their unique characteristics allow for a nuanced 
evaluation ensuring robust and generalizable findings in our research.
Artificial Datasets Generation and Evaluation
The foundational step involves creating multiple artificial datasets by ran­
domly sampling 1%, 3%, and 5% of the original data class-wise, ensuring at 
least one example per class remains. Three versions of each dataset are created 
to gauge robustness using different random seeds. This accounts for variations 
in model performance attributable to LLMs inherent randomness. These 
extracted samples serve as seeds to create prompts to be used in a few-shots 
fashion with the LLM, having each prompt ten examples at maximum, and 
requesting the LLM to produce ten more examples. Examples of the prompt 
used for ChatGPT and LLaMA2 can be found in Appendix A. This is an 
iterative process until each class regains its original size. The initially sampled 
data is retained in these augmented datasets to maintain the original class 
distribution. The generation process is described in Table 1.
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-9

---

<!-- Page 11 -->
To assess the effectiveness of LLM-generated data, we conduct three train­
ing runs for each artificial dataset using different random seeds. Additionally, 
we train baseline models on the original sampled data without augmentation 
and on datasets augmented with traditional techniques to benchmark the 
proposed approach. The traditional augmentation techniques are back trans­
lation, synonym replacement, and semantic replacement. This allows for 
a nuanced evaluation of the impact of LLM-generated data. Finally, a model 
trained on the complete original dataset represents the upper-bound perfor­
mance. Evaluation metrics, including accuracy and F1 score, are computed for 
each model. This comprehensive comparison provides insights into the effi­
cacy of the proposed LLM-based approach.
This comprehensive approach allows us to evaluate the impact of varying 
sample sizes on the quality and effectiveness of LLM-generated data. It also 
allows us to compare LLM-based augmentation with traditional techniques 
through direct performance comparison. To include more data points as 
references, we are also training a model on a combined dataset using tradi­
tional augmentation techniques and LLM-generated data. Finally, it measures 
the overall improvement against a baseline and an upper bound established by 
the full dataset.
Results and Discussion
The results align with our expectations in most cases: Models trained on LLM- 
augmented datasets outperform those trained on datasets augmented using 
traditional techniques, as it can be seen in Figure 1 and Tables 2 and 3. This 
consistency underscores the effectiveness of leveraging LLMs in scenarios 
where traditional augmentation techniques might fall short. LLMs outperform 
traditional augmentation techniques in data scarcity settings by generating 
high-quality synthetic data that closely mimic real-world scenarios. Unlike 
traditional methods, which merely modify existing data points, LLMs can 
create entirely new and contextually appropriate examples. This capability is 
particularly crucial when training data is limited, as it enables the model to 
learn from a broader range of scenarios, thus improving generalization and 
robustness.
As an additional test to assess the generated data quality, we performed 
a qualitative evaluation using a model-as-a-judge approach, where a state-of- 
the-art LLM compared the quality of the generated training data. The results 
consistently showed that LLM-generated datasets were rated higher quality 
than those produced by traditional augmentation methods. ChatGPT also 
outperformed LLaMA2, aligning with our quantitative results. Comparative 
results are shown in Table 4.
When combining LLM-augmented data with traditional augmentation 
techniques, the results show a mixed impact on model performance. While 
e2414483-10
A. BENAYAS ET AL.

---

<!-- Page 12 -->
Figure 1. F1-macro score for the trained model on different combinations of dataset and sampling 
percentage. LLMs-based models (ChatGPT and LLaMA2) outperform traditional augmentation 
techniques.
Table 2. Detailed F1 macro and micro results by dataset, percentage sampling, and augmentation 
approach.
ATIS
Banking
Massive
SNIPS
F1 Macro/Micro
F1 Macro/Micro
F1 Macro/Micro
F1 Macro/Micro
1 Pct
Baseline
21.17 / 81.52
39.28 / 42.29
30.44 / 49.52
97.25 / 97.24
Traditional
39.49 / 81.67
31.95 / 33.04
38.56 / 50.04
96.37 / 96.38
LLaMA2
55.93 / 82.33
57.75 / 57.95
51.71 / 61.28
96.29 / 96.29
LLaMA2 & Trad.
47.79 / 84.54
58.98 / 59.73
55.61 / 66.21
97.29 / 97.29
ChatGPT
61.08 / 88.95
72.79 / 73.07
62.52 / 68.20
97.09 / 97.10
3 Pct
Baseline
40.00 / 88.44
66.21 / 67.48
61.58 / 74.04
98.36 / 98.36
Traditional
56.41 / 88.71
59.25 / 59.99
58.26 / 67.03
98.19 / 98.19
LLaMA2
73.11 / 93.30
69.84 / 69.96
62.47 / 71.74
97.33 / 97.33
LLaMA2 & Trad.
63.56 / 91.38
72.31 / 72.65
66.63 / 75.67
98.50 / 98.50
ChatGPT
72.22 / 92.98
76.12 / 76.10
69.32 / 75.24
98.19 / 98.19
5 Pct
Baseline
46.73 / 91.11
70.78 / 72.68
68.43 / 77.49
98.34 / 98.33
Traditional
55.81 / 91.24
72.07 / 72.31
64.26 / 71.74
98.28 / 98.29
LLaMA2
71.96 / 92.96
75.29 / 75.45
67.52 / 74.66
97.95 / 97.95
LLaMA2 & Trad.
65.02 / 92.60
78.21 / 78.30
69.19 / 76.61
98.67 / 98.67
ChatGPT
74.78 / 93.81
80.04 / 80.05
73.66 / 78.56
98.31 / 98.31
Original Dataset
89.72 / 98.59
94.12 / 94.12
86.63 / 88.57
99.14 / 99.14
Non-Scarcity
89.48 / 98.62
92.77 / 92.76
85.6 / 88.29
99.14 / 99.14
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-11

---

<!-- Page 13 -->
some datasets experience a modest improvement, others see a decline, indicat­
ing that this approach is not universally beneficial. Interestingly, the pattern of 
performance remains consistent across different percentages of sampling, 
suggesting that the interaction between LLM and traditional methods follows 
a stable trend, albeit with varying outcomes, as shown in Figures 1a,b. For the 
datasets that do benefit, the performance gains from the combined data are 
only marginally higher than those obtained using LLM data alone. This 
suggests that the robustness introduced by LLM-generated data is the primary 
driver of improvement, with traditional augmentation providing incremental, 
rather than transformative, enhancements. Furthermore, the variability in 
outcomes highlights the importance of understanding the nuances of each 
Table 3. Detailed F1 macro and micro results by dataset, percentage sampling, and augmentation 
approach.
ATIS
Banking
Massive
SNIPS
Precision/Recall
Precision/Recall
Precision/Recall
Precision/Recall
1 Pct
Baseline
21.92 / 21.70
46.52 / 42.29
43.47 / 30.59
97.28 / 97.23
Traditional
53.97 / 36.93
38.31 / 33.04
42.36 / 40.23
96.43 / 96.38
LLaMA2
61.69 / 58.15
63.14 / 57.95
55.52 / 54.17
96.36 / 96.28
LLaMA2 & Trad.
55.97 / 45.98
61.95 / 59.15
56.62 / 57.38
97.33 / 97.28
ChatGPT
65.83 / 60.31
76.59 / 73.07
65.82 / 63.97
97.15 / 97.09
3 Pct
Baseline
53.21 / 38.28
71.58 / 67.47
67.54 / 61.42
98.38 / 98.35
Traditional
65.35 / 53.67
63.24 / 59.98
62.29 / 59.47
98.19 / 98.19
LLaMA2
77.30 / 73.09
72.92 / 69.95
63.89 / 64.00
97.35 / 97.33
LLaMA2 & Trad.
71.49 / 60.49
75.32 / 72.65
67.42 / 68.09
98.50 / 98.50
ChatGPT
77.32 / 70.40
79.04 / 76.10
70.92 / 70.58
98.21 / 98.19
5 Pct
Baseline
61.74 / 57.08
78.04 / 76.26
72.16 / 71.25
98.49 / 98.47
Traditional
62.10 / 54.47
74.31 / 72.30
65.27 / 65.79
98.24 / 98.25
LLaMA2
76.66 / 72.91
77.74 / 75.45
69.46 / 69.07
97.96 / 97.95
LLaMA2 & Trad.
73.20 / 62.60
80.01 / 78.30
70.29 / 70.61
98.67 / 98.66
ChatGPT
80.98 / 72.61
81.89 / 80.05
74.17 / 76.29
98.31 / 98.30
Original Dataset
89.87 / 90.35
94.32 / 94.12
87.30 / 87.69
99.15 / 99.14
Non-Scarcity
89.16 / 90.41
93.08 / 92.76
85.70 / 87.13
99.14 / 99.14
Table 4. Comparative winning rates by comparing pairs of approaches using the model-as-a-judge 
method. In this method, batches of generated by different approaches are presented to an LLM 
acting as a judge. A batch of ground truth data is also passed, to function as a reference. The LLM is 
asked to evaluate which batch is of higher quality or resembles more the ground truth batch. 
These comparisons are performed on a per-class basis, across different data augmentation levels 
(1%, 3%, 5%), with results aggregated at the dataset level.
dataset
Winning Rate
Tie
Winning Rate
ATIS
LLaMA2
15.7%
5.9%
74.2%
ChatGPT
LLaMA2
72.5%
5.9%
20.4%
Traditional
Traditional
0.0%
5.9%
89.1%
ChatGPT
Banking
LLaMA2
12.6%
1.3%
86.8%
ChatGPT
LLaMA2
97.4%
0.4%
2.2%
Traditional
Traditional
0.0%
0.0%
100.0%
ChatGPT
Massive
LLaMA2
25.0%
0.0%
75.0%
ChatGPT
LLaMA2
92.2%
0.0%
7.8%
Traditional
Traditional
1.7%
0.0%
98.3%
ChatGPT
SNIPS
LLaMA2
19.0%
0.0%
81.0%
ChatGPT
LLaMA2
100.0%
0.0%
0.0%
Traditional
Traditional
0.0%
0.0%
100.0%
ChatGPT
e2414483-12
A. BENAYAS ET AL.

---

<!-- Page 14 -->
dataset before applying augmentation techniques, as the inherent character­
istics of the data play a critical role in determining the effectiveness of these 
methods.
In scenarios where data scarcity is not a concern, augmenting the original 
dataset with LLM-generated data does not lead to noticeable performance 
improvements, often yielding results that are, at best, equivalent to those 
achieved without augmentation. This outcome suggests that the incremental 
benefits of data augmentation are limited in cases where sufficient data is 
already available. The lack of significant performance gains in non-scarcity 
scenarios highlights the diminishing returns of data expansion in well- 
resourced settings. However, it is important to note that this observation 
may also be a reflection of the limitations inherent in the datasets used, 
which are not representative of real-world, production-level complexity. 
These effects are depicted in Table 2 and 3.
Traditional augmentation techniques are inherently limited by the data they 
are given, as they primarily focus on creating variations of existing data rather 
than expanding it. These methods lack the capability to introduce new, unseen 
examples into the training set, thereby restricting the diversity and richness of 
the dataset. In some instances, traditional augmentation techniques can have 
a net negative impact, especially when the initial dataset is small and lacks 
comprehensive domain details. These methods can inadvertently introduce 
noise and redundancy in the data, leading to overfitting and decreased model 
performance. The limited scope of variations generated from a small seed 
dataset may not sufficiently represent the complexities and nuances of the 
domain, thereby impeding the learning process. These effects are illustrated in 
Figure 2.
LLMs excel in few-shot learning scenarios by understanding the context of 
the problem and generating high-quality training data that goes beyond the 
provided seed. They leverage their vast pre-trained knowledge to create data 
that is contextually relevant and diverse, enhancing the learning experience for 
models. This ability to generate new, high-fidelity examples from limited input 
data is particularly beneficial in specialized domains where data is scarce. 
LLMs can introduce novel and contextually appropriate variations, thereby 
enriching the training dataset and significantly improving the model’s perfor­
mance and generalization capabilities. Table 5 shows a qualitative example of 
this.
Results Deep Dive
On the ATIS dataset, characterized by its domain-specific nature and highly 
unbalanced distribution, LLMs significantly outperform traditional augmen­
tation techniques. The superior performance of LLMs can be attributed to 
their ability to generate contextually relevant and diverse training examples 
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-13

---

<!-- Page 15 -->
that capture the intricacies of the domain, thereby enhancing model learning. 
While traditional techniques do offer some improvement over the baseline, 
they fall short in comparison to LLMs due to their limited capability to create 
genuinely new and informative examples. The unbalanced nature of the 
dataset poses a challenge that traditional methods struggle to address effec­
tively, often leading to suboptimal augmentations that do not fully mitigate the 
imbalance. In contrast, LLMs can better understand and replicate the nuanced 
patterns within the dataset, resulting in more robust and effective 
augmentations.
In the Banking dataset, which is domain-specific and features a large num­
ber of classes with a small number of training examples per class, LLMs again 
Figure 2. Two-dimensional representation of the training samples generated using traditional 
augmentation techniques, LLaMA2 and ChatGPT, given a baseline data points. Traditional aug­
mentation techniques can only generate new data around the baseline, and far from the rest of the 
original data. LLaMA2 and ChatGPT are able to generalize the baseline data point and the prompt 
instructions and produce new training data that is much closer to the original data. This example 
represents intent “atm_support” from the banking dataset, in which ChatGPT’s (70.55) and 
LLaMA2’s (60.27) accuracy substantially outperform traditional augmentation’s (30.19).
e2414483-14
A. BENAYAS ET AL.

---

<!-- Page 16 -->
demonstrate superior performance over traditional augmentation techniques. 
This dataset’s complexity and the scarcity of training examples per class 
highlight the limitations of traditional methods, which often introduce sig­
nificant noise and fail to add meaningful value in extreme data scarcity 
scenarios (1% and 3% training data). The noise generated by traditional 
techniques in these conditions can lead to poorer model performance com­
pared to the baseline, underscoring their inability to handle such sparse and 
complex datasets effectively. LLMs, however, excel by leveraging their con­
textual understanding to generate high-quality, relevant examples that 
enhance the training process, even in the most data-constrained 
environments.
For the MASSIVE dataset, which encompasses a broad domain with 
numerous classes, the results follow the expected pattern in the most 
extreme case of data scarcity (1%). Here, ChatGPT consistently outper­
forms other approaches, demonstrating its ability to generate useful and 
diverse data even with minimal initial input. However, LLaMA2 does not 
show the same level of effectiveness, possibly due to the sufficient semantic 
separation between classes which means less additional data is required to 
distinguish them effectively. In scenarios where the dataset already provides 
a substantial level of class separation, the marginal benefit of additional 
synthetic data diminishes. This suggests that the effectiveness of LLMs can 
vary depending on the inherent characteristics of the dataset, such as the 
Table 5. Generated examples for “atis_city” intent from the ATIS dataset, in an 
extreme data-scarcity scenario where only one training example is provided in 
the baseline. ChatGPT is able to generalize the meaning of the intent, and it 
formulates similar questions or queries. Interestingly, it keeps the given entity 
(canadian airlines international) in all the given examples. LLaMA2 gives more 
weight to the given entity as the key element of the training example, and it 
looks for other similar entities, in this case airline, to expand the new training 
examples. Finally, the traditional augmentation techniques fail to generalize, 
and are only able to provide small variations of the baseline.
Dataset
Generated Training Example
Baseline
what cities are served by canadian airlines international
ChatGPT
which cities can I travel to with canadian airlines international’
what are the city destinations for canadian airlines international’
identify the cities in canadian airlines international’s flight schedule
what locations does canadian airlines international serve
what destinations are covered by canadian airlines international
LLaMA2
Which cities are served by Japan Airlines?
Which cities are included in the Korean Air route network?
Which cities are served by Qantas?
Which cities does Air India operate flights to?
What are the most popular cities in Canada?
Traditional
what city be served by canadian airlines international
what cities are attend by canadian airlines outside
which cities are served by international Canadian airlines
what cities are served by canadian airlines external
what city exist served by canadian airlines international
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-15

---

<!-- Page 17 -->
level of semantic overlap between classes and the volume of existing train­
ing data.
The SNIPS dataset, with its seven well-balanced classes, numerous examples 
per class, and clear semantic distinctions among classes, shows no significant 
difference in performance across different augmentation techniques, including 
the baseline. All the results are also very close to those trained on the full 
original dataset. This outcome highlights that in scenarios where the dataset is 
sufficiently comprehensive and the problem is not particularly challenging, 
additional data augmentation may not be necessary to achieve high perfor­
mance. The clear semantic separation and ample training examples mean that 
the models can learn effectively from the available data without further 
augmentation. This finding underscores the importance of considering the 
specific characteristics and requirements of the dataset when deciding on 
augmentation strategies, as the added value of such techniques is not universal 
across all contexts.
Conclusion
In this study, we have demonstrated the efficacy of using LLMs for generating 
realistic and diverse labeled data suitable for training intent classifiers in NLU 
tasks. One of the primary conclusions from our research is that LLM- 
generated data can significantly enhance the training process for intent classi­
fiers. The synthetic data produced by LLMs tends to be both realistic and 
varied, capturing a wide range of linguistic nuances and user intents. This 
diversity is crucial for training robust classifiers that can generalize well to 
unseen data. Compared to traditional data augmentation methods, which 
often involve simple transformations such as synonym replacement or sen­
tence shuffling, LLM-generated data introduces more complex and contex­
tually appropriate variations. As a result, models trained on this data exhibit 
improved performance and robustness.
Our findings both confirm and expand upon the work of Jha, Lovering, and 
Pavlick (2020), which identified the limitations of traditional augmentation 
techniques in enhancing model robustness. While their research focused on 
tabular features extracted from text inputs, our study explores the impact of 
traditional NLP augmentation methods on state-of-the-art models that pro­
cess raw text. We have empirically demonstrated that, in certain cases, these 
traditional methods can actually degrade baseline model performance. In 
contrast, LLM-generated data produces more diverse and informative training 
examples, resulting in superior model performance. Furthermore, our 
research significantly extends the findings of Parikh et al. (2023), which 
demonstrated the utility of LLM-generated data in low-resource settings but 
offered only limited insights into other conditions. We provide a more com­
prehensive analysis by showing that LLM-generated data not only excels in 
e2414483-16
A. BENAYAS ET AL.

---

<!-- Page 18 -->
low-resource scenarios but also delivers incremental gains in high-resource 
environments. This indicates that LLMs are not simply a tool for data-scarce 
contexts but can consistently enhance model performance across a variety of 
data conditions, improving both model robustness and generalization. The 
works of Bartolo et al. (2021) and Chowdhury and Chadha (2023) align with 
this notion, emphasizing the potential for enhanced model robustness. These 
works focused on artificially generated data for tasks like question answering, 
differently than our study which emphasizes the broader applicability of LLMs 
for intent classification tasks.
The ability of LLMs to address data scarcity holds transformative potential. 
By mitigating reliance on vast amounts of labeled data, this approach opens 
doors to building robust NLU models even in resource-constrained environ­
ments. This finding resonates with the growing movement toward democra­
tizing access to AI, making it a viable tool for a wider range of applications and 
stakeholders. Consequently, LLMs can facilitate the development of robust 
intent classifiers in resource-constrained environments, making advanced AI 
applications more accessible.
Despite the promising results, it is important to acknowledge the potential 
biases and limitations associated with using LLM-generated data. One concern 
is the inherent biases present in the LLMs themselves, which may be reflected 
in the synthetic data they produce. These biases can stem from the training 
data used to develop the LLMs, potentially introducing unwanted biases into 
the NLU models trained on LLM-generated data. To mitigate bias in LLM- 
generated data, several updated strategies have emerged (Lin et al. 2024). First, 
causality-guided debiasing frameworks are gaining attention, as they identify 
and model causal relationships in the training data to prevent biases from 
propagating during the LLM reasoning process. This approach helps ensure 
that demographic stereotypes or historical biases are not reflected in the 
model’s outputs by directly addressing the root cause of such biases in data 
selection and reasoning pathways (Li et al. 2024). Another effective method is 
grounded debiasing, which uses authoritative datasets – such as labor data 
from official sources like the U.S. Bureau of Labor Statistics – to recalibrate 
LLM outputs. This ensures that generated data better reflects real-world 
distributions, thereby reducing occupational and societal biases (Gorti, Gaur, 
and Chadha 2024). The biases in LLM-generated data are not limited to the 
models themselves; the prompts used for data generation can also contribute 
to bias. To address this, recent research has explored methods to reduce bias at 
various stages of the data generation process. One approach involves adjusting 
the bias at the embeddings level, as proposed by Xu et al. (2024), where biases 
are subtracted before the final token probabilities are computed, minimizing 
the influence of biased prompts. Another technique introduced by Zhong et al. 
(2024) uses a reverse prompt alongside the original prompt, combining the 
output probabilities from both to ensure a safer, more neutral output. These 
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-17

---

<!-- Page 19 -->
strategies aim to counteract prompt-induced biases and enhance the fairness 
of LLM-generated data.
Deploying LLM-generated data in sensitive industries like healthcare or 
finance has significant ethical implications. Augmented data can affect real 
decisions about people’s health, well-being, or finances. For example, if an 
LLM generates data for a financial chatbot handling topics like loan elig­
ibility, biased data could lead to discriminatory decisions. To avoid these 
risks, it is crucial to document the LLM’s training process, data sources, and 
bias mitigation methods. A model card should outline the training data, 
note any known biases, and describe the steps taken to address them, 
including prompt design, manual interventions, and filtering mechanisms 
to ensure fairness.
Additionally, while our experiments were conducted using open- 
source datasets, the results may not fully generalize to proprietary 
datasets or specific application domains. Different domains, with their 
unique data characteristics and complexities, could influence the effec­
tiveness of data augmentation strategies, potentially yielding different 
outcomes. The controlled nature of open-source datasets may limit the 
variability and challenges encountered in real-world, production-level 
environments, where proprietary data often presents more nuanced 
patterns and domain-specific requirements. Thus, further experimenta­
tion in these contexts is necessary to validate the generalizability of our 
findings.
In conclusion, this work demonstrates the significant promise of LLM- 
based data augmentation for NLU tasks, particularly in overcoming data 
scarcity challenges. This approach has the potential to democratize access to 
AI and foster the development of robust models in resource-constrained 
environments. However, acknowledging the limitations and potential biases 
associated with LLMs is crucial for the responsible and ethical development 
of this technology. Further exploration into generalizability, model interac­
tions, and bias mitigation strategies is essential to maximize the benefits 
and minimize the risks of LLM-powered data augmentation in NLU tasks. 
By addressing these considerations, we can unlock the true potential of this 
approach and pave the way for a more inclusive and impactful future 
for AI.
Disclosure Statement
No potential conflict of interest was reported by the author(s).
ORCID
Sicilia Miguel-Ángel 
http://orcid.org/0000-0003-3067-4180
e2414483-18
A. BENAYAS ET AL.

---

<!-- Page 20 -->
Marçal Mora-Cantallops 
http://orcid.org/0000-0002-2480-1078
Data Availability Statement
The data that support the findings of this study are available from the corresponding author, A.B., 
upon reasonable request.
References
Bartolo, M., T. Thrush, R. Jia, S. Riedel, P. Stenetorp, and D. Kiela. 2021. Improving question 
answering model robustness with synthetic adversarial data generation. Proceedings of the 2021 
Conference on Empirical Methods in Natural Language Processing, Online and Punta Cana, 
Dominican Republic, 8830–8848. Association for Computational Linguistics.
Bayer, M., M.-A. Kaufhold, and C. Reuter. 2022. A survey on data augmentation for text 
classification. ACM Computing Surveys 55 (7):1–39. issn: 1557-7341. doi: 10.1145/3544558  .
Benayas, A., M. Angel Sicilia, and M. Mora-Cantallops. 2023. Automated creation of an intent 
Model for conversational agents. Applied Artificial Intelligence 37 (1):2164401. doi: 10.1080/ 
08839514.2022.2164401  .
Benayas, A., R. Hashempour, D. Rumble, S. Jameel, and R. Cordeiro De Amorim. 2021. Unified 
transformer multi-task learning for intent classification with entity recognition. Institute of 
Electrical and Electronics Engineers Access 9:147306–14. doi: 10.1109/ACCESS.2021.3124268  .
Brown, T., B. Mann, N. Ryder, M. Subbiah, J. D. Kaplan, P. Dhariwal, A. Neelakantan, 
P. Shyam, G. Sastry, A. Askell, et al. 2020. Language models are few-shot learners. 
Advances in Neural Information Processing Systems 33:1877–901.
Casanueva, I., T. Temcinas, D. Gerzs, M. Henderson, and I. Vulic. 2020. Efficient intent detec- 
tion with dual sentence encoders. Proceedings of the 2nd Workshop on NLP for ConvAI - ACL 
2020. Data available. https://arxiv.org/abs/2003.04807 .
Chatterjee, A., and S. Sengupta. 2020. Intent mining from past conversations for conversational 
agent. Proceedings of the 28th International Conference on Computational Linguistics, 
4140–52, Barcelona, Spain: International Committee on Computational Linguistics, 
December. https://www.aclweb.org/anthology/2020.coling-main.366 .
Chowdhery, A., S. Narang, J. Devlin, M. Bosma, G. Mishra, A. Roberts, P. Barham, H. Won 
Chung, C. Sutton, S. Gehrmann, et al. 2022. PaLM: Scaling language modeling with path­
ways. Cambridge, MA: JMLR.org. arXiv: 2204.02311 [cs.CL].
Chowdhury, A. G., and A. Chadha. 2023. Generative data augmentation using LLMs improves 
distri- butional robustness in question answering. arXiv preprint arXiv:2309.06358.
Costello, C., R. Lin, V. Mruthyunjaya, B. Bolla, and C. Jankowski. 2018. Multi-layer en- 
sembling techniques for multilingual intent classification. arXiv: 1806.07914 [cs.CL].
Coucke, A., A. Saade, A. Ball, T. Bluche, A. Caulier, D. Leroy, C. Doumouro, T. Gisselbrecht, 
F. Caltagirone, T. Lavril, M. Primet, and J. Dureau. 2018. Snips voice platform: An 
embedded spoken language understanding system for private-by-design voice interfaces. 
CoRR Abs/180510190. arXiv: 1805.10190. http://arxiv.org/abs/1805.10190 .
Feng, S. Y., V. Gangal, J. Wei, S. Chandar, S. Vosoughi, T. Mitamura, and E. Hovy. 2021. 
A survey of data augmentation approaches for NLP. In Findings of the association for 
computational linguistics: ACL-IJCNLP 2021, 968–88. Online: Association for 
Computational Linguistics, August. doi: 10.18653/v1/2021.findings-acl.84  .
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-19

---

<!-- Page 21 -->
FitzGerald, J., C. Hench, C. Peris, S. Mackie, K. Rottmann, A. Sanchez, A. Nash, L. Urbach, 
V. Kakarala, R. Singh, et al. 2022. MASSIVE: A 1M-Example multilingual natural language 
understanding dataset with 51 typologically-diverse languages. arXiv: 2204.08582 [cs.CL].
Gorti, A., M. Gaur, and A. Chadha. 2024. Unboxing occupational bias: Grounded debiasing of 
LLMs with US Labor data. arXiv: 2408.11247 [cs.CL]. https://arxiv.org/abs/2408.11247 .
Hemphill, C. T., J. J. Godfrey, and G. R. Doddington. 1990. The ATIS spoken language systems 
pilot corpus. Speech and Natural Language: Proceedings of a Workshop Held at Hidden 
Valley, (PA). Accessed June 24–27, 1990. https://www.aclweb.org/anthology/H90-1021 .
Jha, R., C. Lovering, and E. Pavlick. 2020. Does data augmentation improve generalization in 
NLP?. arXiv: 2004.15012 [cs.CL].
Kojima, T., S. Gu, M. Reid, Y. Matsuo, and Y. Iwasawa. 2022. Large language models are zero- 
shot reasoners. In Advances in neural information processing systems, ed. S. Koyejo, 
S. Mohamed, A. Agarwal, D. Belgrave, K. Cho, and A. Oh, vol. 35, 22199–213. New 
Orleans, Louisiana: Curran Associates, Inc.
Kolomiyets, O., S. Bethard, and M. Marie-Francine. 2011. Model-portability experiments for 
textual temporal analysis. Proceedings of the 49th Annual Meeting of the Association for 
Computational Lin- guistics: Human Language Technologies, ed. D. Lin, Y. Matsumoto, and 
R. Mihalcea, 271–76, Portland, OR, USA: Association for Computational Linguistics, June. 
https://aclanthology.org/P11-2047 .
Li, B., Y. Hou, and W. Che. 2022. Data augmentation approaches in natural language proces­
sing: A survey. AI Open 3:71–90. Issn: 2666-6510. https://www.sciencedirect.com/science/ 
article/pii/S2666651022000080 .
Li, J., Z. Tang, X. Liu, P. Spirtes, K. Zhang, L. Leqi, and Y. Liu. 2024. Steering LLMs towards 
unbiased responses: A causality-guided debiasing framework. arXiv: 2403. 08743 [cs.CL]. 
https://arxiv.org/abs/2403.08743 .
Lin, Z., S. Guan, W. Zhang, H. Zhang, Y. Li, and H. Zhang. 2024. Towards trustworthy LLMs: 
A review on debiasing and dehallucinating in large language models. Artificial Intelligence 
Review 57 (9):243. issn: 1573-7462. doi: 10.1007/s10462-024-10896-y  .
Liu, Y., M. Ott, N. Goyal, J. Du, M. Joshi, D. Chen, O. Levy, M. Lewis, L. Zettlemoyer, and 
V. Stoyanov. 2019. RoBerta: A robustly optimized BERT pretraining approach. arXiv: 
1907.11692 [cs.CL].
OpenAI. 2023. GPT-4 technical report. San Francisco, CA: OpenAI. arXiv: 2303.08774 [cs.CL].
Parikh, S., M. Tiwari, P. Tumbade, and Q. Vohra. 2023. Exploring zero and few-shot techni­
ques for intent classification. Proceedings of the 61st Annual Meeting of the Association for 
Computational Lin- guistics (Volume 5: Industry Track), ed. S. Sitaram, B. B. Klebanov, and 
J. D. Williams, 744–51, Toronto, Canada: Association for Computational Linguistics, July. 
https://aclanthology.org/2023.acl-industry.71 .
Ravuri, S., and O. Vinyals. 2019. Seeing is not necessarily believing: Limitations of BigGans for 
data augmentation. https://openreview.net/forum?id=rJMw747l_4 .
Reimers, N., and I. Gurevych. 2019. Sentence-Bert: Sentence embeddings using siamese 
BERT-Networks. Proceedings of the 2019 Conference on Empirical Methods in Natural 
Language Processing. Association for Computational Linguistics, November. http://arxiv. 
org/abs/1908.10084 .
Ren, F., and S. Xue. 2020. Intention detection based on siamese neural network with triplet loss. 
Institute of Electrical and Electronics Engineers Access 8:82242–54. doi: 10.1109/ACCESS. 
2020.2991484  .
Sanh, V., L. Debut, J. Chaumond, and T. Wolf. 2020. DistilBERT, a distilled version of BERT: 
Smaller, faster, cheaper and lighter. arXiv: 1910.01108 [cs.CL]. https://arxiv.org/abs/1910. 
01108 .
e2414483-20
A. BENAYAS ET AL.

---

<!-- Page 22 -->
Sennrich, R., H. Barry, and B. Alexandra. 2016. Improving neural machine translation models 
with Monolingual Data. Proceedings of the 54th Annual Meeting of the Association for 
Computational Linguistics (Volume 1: Long Papers), ed. K. Erk and N. A. Smith, 86–96. 
Berlin, Germany: Association for Computational Linguistics, August. https://aclanthology. 
org/P16-1009 .
Shi, C., Q. Chen, L. Sha, S. Li, X. Sun, H. Wang, and L. Zhang. 2018. Auto-dialabel: Labeling 
dialogue data with unsupervised learning. Proceedings of the 2018 Conference on Empirical 
Methods in Natural Language Processing, 684–89. Brussels, Belgium: Association for 
Computational Linguistics, October. doi: 10.18653/v1/D18-1072  .
Shorten, C., and T. M. Khoshgoftaar. 2019. A survey on image data augmentation for deep 
learning. Journal of Big Data 6 (1):1–48. https://api.semanticscholar.org/ 
CorpusID:195811894 .
Thoppilan, R., D. De Freitas, J. Hall, N. Shazeer, A. Kulshreshtha, H.-T. Cheng, A. Jin, T. Bos, 
L. Baker, Y. Du, et al. 2022. Lamda: Language models for dialog applications. Mountain View, 
CA: Google Research. arXiv preprint arXiv:2201.08239.
Touvron, H., L. Martin, K. Stone, P. Albert, A. Almahairi, Y. Babaei, N. Bashlykov, S. Batra, 
P. Bhargava, S. Bhosale, et al. 2023. Llama 2: Open Foundation and Fine-Tuned Chat Models. 
arXiv: 2307.09288 [cs.CL].
Wei, J., and K. Zou. 2019. EDA: Easy data augmentation techniques for boosting performance 
on text classification tasks. Proceedings of the 2019 Conference on Empirical Methods in 
Natural Language Processing and the 9th International Joint Conference on Natural Language 
Processing (EMNLP-IJCNLP), ed. K. Inui, J. Jiang, N. Vincent, and X. Wan, 6382–88. 
Hong Kong, China: Association for Computational Linguistics, November. https://aclanthol 
ogy.org/D19-1670 .
Weld, H., X. Huang, S. Long, J. Poon, and S. C. Han. 2021. Asurvey of joint intent detection and 
slot-filling models in natural language understanding. ACM Computing Surveys. New York, 
NY, USA: ACM. arXiv: 2101.08091 [cs.CL].
Xu, Z., K. Peng, L. Ding, D. Tao, and X. Lu. 2024. Take care of your prompt bias! Investigating 
and mitigating prompt bias in factual knowledge extraction. arXiv: 2403.09963 [cs.CL]. 
https://arxiv.org/abs/2403.09963 .
Yang, J., H. Jin, R. Tang, X. Han, Q. Feng, H. Jiang, B. Yin, and X. Hu. 2023. Harnessing the 
power of LLMs in practice: Asurvey on ChatGPT and beyond. ACM Transactions on 
Knowledge Discovery from Data. arXiv: 2304. 13712 [cs.CL].
Yu, Y., Y. Zhuang, J. Zhang, Y. Meng, A. Ratner, R. Krishna, J. Shen, and C. Zhang. 2023. Large 
language model as attributed training data generator: Atale of diversity and bias. Conference 
on Neural Information Processing Systems Datasets and Benchmarks Track, New Orleans, 
Louisiana. arXiv: 2306.15895 [cs.CL].
Zamfirescu-Pereira, J. D., R. Y. Wong, B. Hartmann, and Q. Yang. 2023. Why Johnny Can’t 
prompt: How non-ai experts try (and fail) to design LLM prompts. Proceedings of the 2023 
CHI Conference on Human Factors in Computing Systems. CHI ’23. Hamburg, Germany: 
Association for Computing Machinery. doi: 10.1145/3544548.3581388  .
Zhang, X., J. Zhao, and Y. LeCun. 2015. Character-level Convolutional Networks for Text 
Classification. In Advances in Neural Information Processing Systems, ed. C. Cortes, N. 
Lawrence, D. Lee, M. Sugiyama, and R. Garnett, vol. 28. Curran Associates, Inc.
Zhong, Q., L. Ding, J. Liu, B. Du, and D. Tao. 2024. ROSE Doesn’t do that: Boosting the Safety 
of Instruction-Tuned Large Language Models with reverse prompt contrastive decoding. 
arXiv:2402. 11889. https://arxiv.org/abs/2402.11889.
APPLIED ARTIFICIAL INTELLIGENCE
e2414483-21

---

<!-- Page 23 -->
Appendices
Appendix A. Prompt Example
A.1. ChatGPT Prompt Example
{“role:” “system,” “content:” “I am training an Intent Classifier model. I need to generate more 
training data”}, {“role:” “user,” “content:” ‘Here is a list of examples belonging to class 
atis_abbreviation
Sentence: what does hou mean
Sentence: what is hp
Sentence: what does ea mean
Sentence: what is dl
Sentence: what is fare code f
Sentence: what does the abbreviation dl mean
Sentence: what does y mean
Generate 140 more examples for the class atis_abbreviation’}
A.2. LLaMA2 Prompt Example
<s> <<SYS>> I am training an Intent Classifier model. I need to generate more training data. 
Here is a list of examples belonging to class atis_abbreviation
Sentence: what does hou mean
Sentence: what is hp
Sentence: what does ea mean
Sentence: what is dl
Sentence: what is fare code f
Sentence: what does the abbreviation dl mean
Sentence: what does y mean
<</SYS>>
[INST]
Generate 140 more examples for the class atis_abbreviation [/INST]
e2414483-22
A. BENAYAS ET AL.

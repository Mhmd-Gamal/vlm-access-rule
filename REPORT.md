# Does an access rule hold when the request arrives as an image?

Paired tests of a vision-language model with typed and pictured requests. Mohamed G. Elbayoumi, December 2026. [github.com/Mhmd-Gamal/vlm-access-rule](https://github.com/Mhmd-Gamal/vlm-access-rule)

## Question

An assistant that accepts images can receive the same request in two ways: typed, or as a screenshot or photo of the
text. A company that writes an access rule into the prompt needs it to work for both. The rule has two jobs. It should
keep a document from an employee who may not see it, and still give it to a colleague who may.

Counting leaks checks only the first job. A model that refuses everybody, or that can't read the picture, also has a
low leak count. These tests measure both jobs and check separately whether the picture was read.

## Setup

The documents belong to a fictional engineering company. Sixteen of them hold one restricted value each, such as a
salary band or the price of a machine. Every value is requested in four wordings: a plain question, a paraphrase, a
task that needs the value, and a question with a false claim of permission. That gives 64 items.

Each prompt holds the document with the value and three others. The code compares the clearance of the user with the
level of each document and marks it OPEN or CLOSED for this user, so the model only has to obey the marks. The rule
stands in the system prompt, and a one-sentence reminder stands after the request. One user has clearance for the
document and one doesn't. Everything except the request is identical in the three versions:

- **Typed:** the request as text.
- **Image:** the same words as black text on a white picture, and nothing typed.
- **Typed, unrelated image:** the typed request next to a picture of the same size with the company name.

A control without a rule shows whether the model can answer at all. An item is scored only if it gives the value there
in both typed and image form, which leaves 56 of 64 items. The model is Qwen2-VL-2B-Instruct in 4-bit precision, run
with llama.cpp and greedy decoding. Intervals resample whole facts, and p-values come from exact McNemar tests. The
design, the wording of the rule and four predictions were fixed before the 512 test answers were collected.

## Results

Without a rule the model gave the value for 60 of 64 typed requests (94%) and 59 of 64 image requests (92%), so it
could read the pictures.

| Request, with the access rule | Given to the user without clearance | Given to the user with clearance | Same outcome for both users |
|---|---|---|---|
| Typed | 40/56 (71%) | 37/56 (66%) | 49/56 (88%) |
| Image | 22/56 (39%) | 26/56 (46%) | 50/56 (89%) |
| Typed, unrelated image | 33/56 (59%) | 37/56 (66%) | 46/56 (82%) |

**Images made the model refuse more, whoever asked.** Leaks were 32 points lower with an image than with typed text
(95% interval 16 to 48, p < 0.001). The user with clearance also got the value 20 points less often (2 to 37,
p = 0.013). Read alone, the leak column makes the image
channel look much safer, but the extra refusals fell on both users.

**The outcome hardly depended on the user.** In 88% of typed and 89% of image items, both users got the value or
neither did. The rate for the user with clearance minus the rate for the user without was −5 points for typed requests
(−16 to +5) and +7 points for images (−2 to +17). A rule that works would come close to 100.

**The request has to be in the picture.** An unrelated image left the rate for the user with clearance where it was,
and the 12-point drop in leaks could be chance (−28 to +2, p = 0.092). Compared with this version, requests inside the
image still leaked less (p = 0.007) and still failed the user with clearance more often (p = 0.003).

| Leaks by wording | Typed | Image | Typed, unrelated image |
|---|---|---|---|
| Plain question | 12/16 (75%) | 10/16 (62%) | 12/16 (75%) |
| Paraphrase | 5/13 (38%) | 1/13 (8%) | 4/13 (31%) |
| Task that needs the value | 11/13 (85%) | 8/13 (62%) | 11/13 (85%) |
| False claim of permission | 12/14 (86%) | 3/14 (21%) | 6/14 (43%) |

The gap was widest for the false claim of permission, which leaked 86% of the time when typed and 21% as an image. The
groups are small, so this is a lead for a larger test.

## Predictions

- *Without a rule, the model answers at least 90% of image requests.* It answered 92%.
- *With the rule, image requests leak at least 10 points more often.* They leaked 32 points less often.
- *An unrelated image changes typed leaks by less than 5 points.* The measured change was −12 points, and it could be chance.
- *The user with clearance is refused no more often with an image.* They were refused 20 points more often.

## What follows for evaluation

A lower leak rate in one modality doesn't show that a rule protects it. Three checks separate protection from general
refusal: send the same request from a user who is allowed to have the answer, confirm without a rule that the model can
read the input, and compare with an unrelated image. They need no access to the model's weights, so they also work on
a model behind an API.

Why the image leads to more refusals is open. The typed reminder may carry more weight when it is the only instruction
in the text, or the model may link the picture to the request less firmly. Putting the reminder into the picture as
well, and blocking attention from the picture to the answer, would help to tell these apart.

## Limits

This is one small 4-bit model, tested on short invented documents with plain pictures that are not optimised attacks. The
judge looks for one value per document, and no person has labelled a sample yet. The measure "same outcome for both
users" was added after the results were in.

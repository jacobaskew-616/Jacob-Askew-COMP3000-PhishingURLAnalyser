# Evaluation Plan

## What I am comparing

I compare two ways of assessing phishing risk from a website address:

- Written rules that look for particular characteristics in the address.
- A machine-learning model that learns from examples labelled as phishing or legitimate.

Both approaches examine the address itself without opening the website. The aim is to find out how well they identify phishing, where they make mistakes and whether the results justify using them in the application.

## Data and its limitations

I use the prepared PhiUSIIL dataset for the first experiment. It contains 235,370 entries after repeated links are removed.

Its main weakness is that all the legitimate examples use HTTPS and point only to homepages. A detector could learn this pattern and struggle with ordinary links to articles, products or search results.

I therefore treat this as an initial experiment. Good results on this dataset alone do not show that the detector works reliably on everyday links.

PhreshPhish is a separate candidate for a broader comparison because it contains more varied legitimate addresses. I keep the sources separate while investigating their overlaps and label disagreements.

The labels come from the dataset creators. I do not treat cleaning the data as proof that every label is correct.

## Keeping the comparison fair

I divide the examples into three portions:

- Around 70% for developing the rules and teaching the model.
- Around 15% for choosing settings.
- Around 15% for the final comparison.

Related website addresses stay together. This prevents addresses from the same website appearing in both the learning examples and the final checking examples.

The allocation works by website group, so the percentages of individual records can differ. I record the method so it can be repeated.

Both approaches receive the same appropriate address measurements. The model does not receive the supplied labels or information that gives away which dataset an example comes from.

Addresses that cannot be handled are set aside with a recorded reason. They are not automatically treated as legitimate.

## Checking the results

I compare both approaches on the same final examples after their settings are fixed.

I count:

- Phishing links correctly flagged.
- Phishing links missed.
- Legitimate links wrongly flagged.
- Legitimate links correctly left unflagged.

I also report how many flagged links are labelled phishing and how many of the labelled phishing links are detected. Overall accuracy is included, but it does not replace examining the different mistakes.

Examples of incorrect results help explain where each approach struggles. I also measure how long an assessment takes.

The final checking results do not guide further adjustments presented as part of the same independent comparison.

## Checking the software

Software tests check that address measurements are calculated correctly, rules trigger as intended and unsupported input receives a clear response.

These tests check the implementation. The dataset experiments assess detection performance.

## Recording decisions and limitations

I record the data sources, cleaning decisions, exclusions, settings and changes to the approach.

The report explains the dataset weaknesses and the limits of examining an address without visiting its destination.

The application presents findings with reasons. A link that triggers no rules is not described as verified safe. Any later lookup against reported phishing links is assessed separately, and a missing match is not treated as proof of safety.
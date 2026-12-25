<!-- learn-with-phoebe hub banner -->
> ### 📚 Part of [**Learn with Phoebe**](https://phoebefu6.github.io/learn-with-phoebe/)
> The shelf of 259 free, hands-on courses on AI, data, and the craft around them. **[Browse every course ↗](https://phoebefu6.github.io/learn-with-phoebe/)**
<!-- /learn-with-phoebe hub banner -->

# Learn Production GenAI on Bedrock with Phoebe

Six sessions and one AWS lab. You build an assistant that answers patients from a clinic's own leaflets and can move an
appointment, and you find out if it is good enough. A timed Python drill in each session. Helps you prepare for
AWS Generative AI Developer - Professional (AIP-C01). By Phoebe Fu.

- `index.html` - landing page and knowledge map
- `courses/01..06` - the sessions; session 6 ends in a 60-minute live build
- `courses/aws-lab.html` - the lab guide
- `starter/session-01..06` - the drills: `drill.py` to fill in, `test_drill.py`, `solution.py` and data. Standard library only
- `lab/` - the assistant for AWS: a SAM template, two functions, a page, and an optional Knowledge Base

Run a drill: `cd starter/session-01 && python3 -m unittest -v`. Run the tests against the worked answer:
`DRILL=solution python3 -m unittest -v`.

Brackenhall Clinics, its leaflets, the models in the drills and their answers are constructed for teaching. Nothing here is
medical advice. AWS facts were read on AWS's own pages in December 2026 and change often. The lab creates resources in your
AWS account: read `lab/template.yaml` first, and remove them when you finish. This is not an AWS product.

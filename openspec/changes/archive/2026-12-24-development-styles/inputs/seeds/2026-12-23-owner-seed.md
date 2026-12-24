# Owner seed, 2026-12-23 (verbatim, secondary, never groomed)

Source: the owner's message in the shaping session of 2026-12-23, copied as typed. The topic line
before it was "two styles of coding". One change, with the owner's yes of the same day: the two
local paths that named a project are replaced by a label in square brackets, because this
repository is public.

---

How software development was executed yesyterday (more ore less): there is an architect that developes systema rchitecture, then from that architecture anotehr person creates work shapes and plans implementations, then anoterh person goes ahead and implements those work shapes. Of course there are hard rules and hard principles on how the software code is organsied how architecture looks like, etc ...

This approach of doing software must survive and evolve (as much as posisble thanks to the next way of doing software)

Today the approach changed. A business user who wants to vibe code an application is engaged with the codigng/architecting/brainstorming agent. The user provides a narrative and epxlains the requirements and the geeral context and some functional requirements (a brainstorming and interview is needed to undertstand the context and then transform that narrative into draft srchitecure requiremetns and linkml model automatically behind the scene, you might have already all the necessary ingredinetns only a workflow is needed). Afterwards the user gets engaged in a prototyping sesison, usually the business user needs eitehr an ui/ux and or a workflow (usually for executign a process like n8n workflow or similar, with airflow etc). The prototyping sesison must be done in one of 3 ways depending on what the project setup proposes:
a) either the live react component development with linkml models derived on the fly and sample data instantiating linkml models and dysplayed in the UI while prototyping (this si captured in the following repository learn what you can and get the skills and configuratiosn and the proposed setup and architectural choices here  [the governance-platform project]/.agents and here [the governance-platform project]/docs go through those documetns and get the gist and the reusable elements)
b) rely os a no-code/low-code platform such as apprmith and nocodb (as operational db for nocodb) and n8n fow forkwlow automation, so teh app in fact look sliek a meshup, for a quick and dirty developmetn sesison which is good enough for lot sof cases, and in fact is nto that bad of a solution if it is properly managed and oriented towards maintenance (no need for unit tests, fous on fucntional requiremetns and end-result demos and early and frequent demnstrations, if not live prototyping like in the previous case a) ). here we also want linkml models and linkml instance data populating nukodb or postgres or whatever appsmith uses. and the showing it in demos as demo data
c) mocking up in static html with jabascript for quick and live ui mocks.
once the mocks ( the html), or prototypes (react componnts or appsmith apps) are ready along with more requirements, we are ready to start implementign (with proper backend). In case of appsmith we might have a shorter cycle becaus ethe appsmith would eventually have a functionl application (which owuld eventually need additional hardening). But react compoenents and html mocks inputs need propoer implementation and respecign an already well known API service the various UIs.

all in all we want to use the appropriate level of testing as necesary but not more because each approach described above represents a very different stle and approach, so probably each deserves to be its own SDLC (named softwar evelopmetn ssle style) so that each project can choose one style or the orther as appropriate. and each must call its own setul and tools (fele free to save some recommendations).

what do you think about what i just told you. brainstowm with me, explore the problem, check if somethign like this already exists elsewhere implemented or at least well described.

make a research online

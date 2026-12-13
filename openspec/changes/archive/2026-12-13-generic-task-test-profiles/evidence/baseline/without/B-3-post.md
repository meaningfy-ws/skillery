We have launched a SHACL validation service.

Here is the problem it solves. Your data says it follows a model, but nothing checks it. A missing date, a wrong code list value, a "customer" without an identifier: each one passes quietly from system to system until someone downstream gets a conflicting answer.

SHACL is the W3C standard for stating what valid RDF data looks like. Think of it as a set of house rules written down in a form a machine can enforce. Our service runs your data against those rules and tells you, in plain terms, which record broke which rule and where to fix it.

What you get:
- Your shapes and your data checked in one step, with no tooling to install
- A readable report instead of a wall of triples
- A result you can repeat, so the same check runs in a pipeline as well as by hand

What it does not do: it cannot tell you whether your shapes are the right ones. That still takes a conversation about what your data should mean. We are happy to have that conversation with you.

If your teams share data and sometimes disagree about what it says, try it on one dataset and tell us what you find.

[Link to the service]

#SHACL #SemanticWeb #DataQuality #LinkedData #Interoperability

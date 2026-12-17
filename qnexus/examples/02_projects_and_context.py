"""Projects, active-project context, and custom properties.

Everything in Nexus lives inside a project; set it once as the session
context instead of passing project= to every call.
"""

from collections import OrderedDict

import qnexus as qnx

# get_or_create is idempotent by name (plain create() allows duplicate names)
project = qnx.projects.get_or_create(
    name="qnexus-skill-examples",
    description="Scratch project for qnexus skill examples",
)
qnx.context.set_active_project(project)
print(f"Active project: {project.annotations.name}  (id={project.id})")

# --- Custom properties: declare on the project, then tag uploads/jobs -----
existing = {p.annotations.name for p in qnx.projects.get_properties(project)}
if "experiment" not in existing:
    qnx.projects.add_property(
        name="experiment", property_type="string", description="experiment label"
    )
if "n_layers" not in existing:
    qnx.projects.add_property(name="n_layers", property_type="int")
print("\nProperty definitions:")
print(qnx.projects.get_properties(project).df().to_string())

# Tag a circuit upload with properties (must be declared above)
from pytket import Circuit

ref = qnx.circuits.upload(
    circuit=Circuit(2).H(0).CX(0, 1).measure_all(),
    name="bell-tagged",
    properties=OrderedDict(experiment="demo", n_layers=1),
)
print(f"\nUploaded: {ref.annotations.name}")

# Filter by property
print(qnx.circuits.get_all(properties=OrderedDict(experiment="demo")).df().to_string())

# --- Scoped context managers ---------------------------------------------
with qnx.context.using_properties(experiment="demo"):
    # uploads/jobs inside this block are tagged automatically
    pass

# --- Project overview -----------------------------------------------------
print("\nProject summary:")
print(qnx.projects.summarize(project).to_string())

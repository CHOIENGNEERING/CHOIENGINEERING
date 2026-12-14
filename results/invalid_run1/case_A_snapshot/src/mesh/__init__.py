"""mesh — a tiny pure-stdlib polygon mesh kernel used by the bracket generator."""

from mesh.mesh import Mesh
from mesh.primitives import box, prism

__all__ = ["Mesh", "box", "prism"]
__version__ = "0.3.1"

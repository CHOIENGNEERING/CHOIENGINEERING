"""DEPRECATED - do not use, kept for one release cycle (AB3D-118).

This is the pre-0.3 box builder. It built triangles directly instead of quads and had a
sign error on the bottom face, which is why it was replaced by ``mesh.primitives.box``.
Nothing imports it. It is kept so that old pickles of ``LegacyBox`` still load.

The bevel work should be built on ``primitives.prism``, not on this module.
"""


class LegacyBox:
    def __init__(self, size=(10.0, 10.0, 10.0)):
        self.size = size

    def triangles(self):
        raise NotImplementedError("legacy builder disabled; use mesh.primitives.box")


def build(size=(10.0, 10.0, 10.0)):
    """Old entry point. Emits 12 flat triangles with the historical bottom-face bug."""
    raise NotImplementedError("legacy builder disabled; use mesh.primitives.box")

# claude-4 review of the pigtail script

What I ran
Syntax: py_compile passes on both your script and my corrected one.
Stubbed run: I wrote minimal fake bpy/bmesh/mathutils classes and executed both scripts end to end. This checks the Python logic, triangle counts and distances to your spherical skull only. It does not exercise the real Blender API.
Triangle counts: the original gives 3696 hair, 24 clip, 12892 total. The fixed one gives 3684 hair, 24 clip, 12880 total. These are real counts and are well under the 15000 hair cap and 60000 total. The README’s hand arithmetic of 4104 and 13276 is a correct upper bound, because the face-skip and degenerate-strand guard remove some scalp strands.
Clipping: in the original, 16 hair vertices end up inside the skull sphere (R=0.095, closest 0.0938). In the fixed script it is 0 inside, with a closest distance of 0.099.
What I changed
Skull clipping (the only bug confirmed by running): the pigtail root spread f*sp can point toward the head, so strand roots sink a few millimetres into the sphere. I added push_out() and apply it to every ribbon vertex, with a minimum distance of R + SKULL_CLEAR (0.004). The stubbed run shows 0 inside afterwards.
Zero-length scalp strands: if the start direction equals the anchor direction, the strand collapses into zero-area faces. I skip those.
Clips: the box is now rotated to sit flat on the braid (thin axis along the surface normal, long axis along the braid). Before, it was axis-aligned and would sit crooked on a tilted surface. In the stubbed run both clips stay clear of the sphere, at 0.118 versus R of 0.095.
Material lookup: it now finds the Principled node by type, BSDF_PRINCIPLED, instead of the English name "Principled BSDF". I also set use_backface_culling=False explicitly so the double-sided export doesn’t depend on the default.
Export:
If ARMATURE is set, the armature is now selected too. With use_selection=True, an unselected parent is likely left out of the export (not run).
The script switches to Object mode, sets an active object, and links objects to scene.collection rather than context.collection.
If the .blend is unsaved, the // path now falls back to the current working directory.
Head budget: if an object named HEAD_OBJ exists, the budget uses max(measured base-mesh tris, 9172). It does not count modifiers.
What I could not verify
Blender itself: I haven’t run the script, the real bmesh/bpy calls, the export operator, or the assert under 3.x or 4.x.
GLB output: I haven’t checked that the file opens, that both colours survive, or that the materials come out as doubleSided.
Armature parenting: I haven’t checked matrix_parent_inverse, or that bone-parented children come out of the exporter as expected when the armature is selected. I recall the formula being right for BONE parenting, but that is not tested. If the exporter misbehaves, the safer route is a Head vertex group plus an Armature modifier.
Visual fit: how the pigtails, braid and clips look, whether the pigtail tips hit the shoulders or neck, and how they compare to the owner’s reference. All of this rests on the sphere assumption, and ANCH_E, BR_E, BR_Y and the clip position are still guesses.
Pigtail and braid overlap: I did not measure it. By hand it looks like roughly 2 to 4 cm of margin, but that is an estimate.
Shading: normals and shading near the crown.
Preview images: none exist.

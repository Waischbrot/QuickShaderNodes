import bpy
import os

bl_info = {
    "name": "QuickShaderNodes (BaseColor + ORM + Normal)",
    "author": "bollhoefer.dev (Original: MADPLIX)",
    "version": (2, 2, 0),
    "blender": (4, 4, 0),
    "location": "Shader Editor > Ctrl+Shift+F",
    "description": "Builds a full PBR material from BaseColor, ORM and Normal textures",
    "category": "Material",
}

class NODE_OT_add_shader_setup(bpy.types.Operator):
    bl_idname = "node.add_shader_setup"
    bl_label = "Add Shader Node Setup"
    bl_description = "Pick BaseColor, ORM and Normal textures and wire them into a Principled BSDF"
    bl_options = {'REGISTER', 'UNDO'}

    directory: bpy.props.StringProperty(subtype='DIR_PATH')
    files: bpy.props.CollectionProperty(type=bpy.types.PropertyGroup)

    def execute(self, context):
        obj = context.object
        if not obj:
            self.report({'ERROR'}, "No object selected.")
            return {'CANCELLED'}

        # Map filenames to roles
        file_map = {"basecolor": None, "metallic": None, "normal": None}
        for f in self.files:
            fname = f.name.lower()
            if "basecolor" in fname and not file_map["basecolor"]:
                file_map["basecolor"] = f.name
            elif "metallic" in fname and not file_map["metallic"]:
                file_map["metallic"] = f.name
            elif "normal" in fname and not file_map["normal"]:
                file_map["normal"] = f.name
        
        if not all(file_map.values()):
            self.report({'ERROR'}, "Select 3 textures whose names contain basecolor, metallic and normal.")
            return {'CANCELLED'}

        def load_image(name):
            path = os.path.join(self.directory, name)
            return bpy.data.images.load(path, check_existing=True)
        
        mat = obj.active_material
        if not mat:
            mat = bpy.data.materials.new(name="New_Material")
            obj.data.materials.append(mat)

        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        nodes.clear()  # replaces the existing node tree

        output = nodes.new("ShaderNodeOutputMaterial")
        output.location = (1000, 0)

        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (700, 0)
        links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

        # BaseColor
        base_tex = nodes.new("ShaderNodeTexImage")
        base_tex.label = "BaseColor"
        base_tex.location = (0, 200)
        base_tex.image = load_image(file_map["basecolor"])

        # ORM Texture
        orm_tex = nodes.new("ShaderNodeTexImage")
        orm_tex.label = "ORM"
        orm_tex.location = (0, -100)
        orm_tex.image = load_image(file_map["metallic"])
        orm_tex.image.colorspace_settings.name = "Non-Color"

        sep_color = nodes.new("ShaderNodeSeparateColor")
        sep_color.mode = 'RGB'
        sep_color.location = (200, -100)

        # Normal Map
        normal_tex = nodes.new("ShaderNodeTexImage")
        normal_tex.label = "Normal"
        normal_tex.location = (0, -400)
        normal_tex.image = load_image(file_map["normal"])
        normal_tex.image.colorspace_settings.name = "Non-Color"

        normal_map = nodes.new("ShaderNodeNormalMap")
        normal_map.location = (200, -400)

        # BaseColor x AO
        mix_color = nodes.new("ShaderNodeMix")
        mix_color.data_type = 'RGBA'
        mix_color.blend_type = 'MULTIPLY'
        mix_color.inputs[0].default_value = 1.0  # Factor
        mix_color.location = (400, 200)

        links.new(base_tex.outputs["Color"], mix_color.inputs[6])  # A
        links.new(orm_tex.outputs["Color"], sep_color.inputs["Color"])
        links.new(sep_color.outputs["Red"], mix_color.inputs[7])   # B (AO)
        links.new(mix_color.outputs["Result"], bsdf.inputs["Base Color"])

        links.new(sep_color.outputs["Green"], bsdf.inputs["Roughness"])
        links.new(sep_color.outputs["Blue"], bsdf.inputs["Metallic"])

        links.new(normal_tex.outputs["Color"], normal_map.inputs["Color"])
        links.new(normal_map.outputs["Normal"], bsdf.inputs["Normal"])

        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

addon_keymaps = []

def register():
    bpy.utils.register_class(NODE_OT_add_shader_setup)

    wm = bpy.context.window_manager
    if wm.keyconfigs.addon:
        km = wm.keyconfigs.addon.keymaps.new(name='Node Editor', space_type='NODE_EDITOR')
        kmi = km.keymap_items.new("node.add_shader_setup", type='F', value='PRESS', ctrl=True, shift=True)
        addon_keymaps.append((km, kmi))

def unregister():
    for km, kmi in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()

    bpy.utils.unregister_class(NODE_OT_add_shader_setup)

if __name__ == "__main__":
    register()

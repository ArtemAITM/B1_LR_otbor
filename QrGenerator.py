import qrcode
from pathlib import Path


class QrGenerator:

    def __init__(self, codes, models_dir):
        self.qrs = codes
        self.model_dir = Path(models_dir) / "qr_codes"
        self._ensure_directories()

    def _ensure_directories(self):
        textures_dir = self.model_dir / "materials" / "textures"
        scripts_dir = self.model_dir / "materials" / "scripts"
        textures_dir.mkdir(parents=True, exist_ok=True)
        scripts_dir.mkdir(parents=True, exist_ok=True)

    def generate_sdf_part(self, ind, qr):
        x, y = qr["x"], qr["y"]
        s, h = qr["s"], qr["h"]

        return f"""
        <link name="qr_{ind}">
            <pose>{x} {y} {h / 2} 0 0 0</pose>

            <collision name="collision_{ind}">
                <geometry>
                    <box>
                        <size>{s} {s} {h}</size>
                    </box>
                </geometry>
            </collision>

            <visual name="body_{ind}">
                <geometry>
                    <box>
                        <size>{s} {s} {h}</size>
                    </box>
                </geometry>
            </visual>

            <visual name="visual_marker_{ind}">
                <pose>0 0 {h / 2 + 0.0001} 0 0 0</pose>
                <cast_shadows>false</cast_shadows>

                <geometry>
                    <plane>
                        <normal>0 0 1</normal>
                        <size>{s} {s}</size>
                    </plane>
                </geometry>

                <material>
                    <script>
                        <uri>model://qr_codes/materials/scripts</uri>
                        <uri>model://qr_codes/materials/textures</uri>
                        <name>QR/qr_{ind}</name>
                    </script>
                </material>
            </visual>
        </link>
        """

    def generate_material_part(self, ind):
        return f"""
            material QR/qr_{ind}
            {{
                technique
                {{
                    pass
                    {{
                        lighting off
                        texture_unit
                        {{
                            texture qr_{ind}.png
                            filtering none
                        }}
                    }}
                }}
            }}
            """

    def generate_qr_texture(self, ind, qr):
        filepath = (
            self.model_dir
            / "materials"
            / "textures"
            / f"qr_{ind}.png"
        )
        
        code = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=20,
            border=2
        )

        code.add_data(str(qr["label"]))
        code.make(fit=False)

        image = code.make_image(
            fill_color="black",
            back_color="white"
        )

        image.save(filepath)

    def generate_model(self):
        links = ""
        materials = ""

        for index, qr in enumerate(self.qrs.values()):
            links += self.generate_sdf_part(index, qr)
            materials += self.generate_material_part(index)
            self.generate_qr_texture(index, qr)

        sdf = f"""<?xml version="1.0"?>
            <sdf version="1.5">
                <model name="qr_codes">
                    <static>true</static>
                    {links}
                </model>
            </sdf>
            """

        sdf_path = self.model_dir / "model.sdf"
        sdf_path.write_text(sdf, encoding="utf-8")

        material_path = (
            self.model_dir
            / "materials"
            / "scripts"
            / "qr.material"
        )

        material_path.write_text(materials, encoding="utf-8")
import cv2
from pathlib import Path

map_path = Path("/home/clover/catkin_ws/src/clover/aruco_pose/map/map.txt")

with open(map_path, "w") as f:
    f.write("# id\tlength\tx\ty\tz\trot_z\trot_y\trot_x\n")

    for y in range(8):
        for x in range(10):
            f.write(f"{10 * y + x}\t0.3\t{float(x)}\t{float(y)}\t0\t0\t0\t0\n")


sdf_path = Path(
    "/home/clover/catkin_ws/src/clover/clover_simulation/models/aruco_cmit_txt/aruco_model.sdf"
)

content = """<?xml version="1.0"?>
<sdf version="1.5">
    <model name="aruco_2_99">
        <static>true</static>
        <link name="aruco_2_99_link">
"""

for y in range(8):
    for x in range(10):
        marker_id = 10 * y + x

        content += f"""
            <visual name="visual_marker_2_{marker_id}">
                <pose>{float(x)} {float(y)} 0 0 0 0</pose>
                <cast_shadows>false</cast_shadows>
                <geometry>
                    <box>
                        <size>0.3 0.3 1e-3</size>
                    </box>
                </geometry>
                <material>
                    <script>
                        <uri>model://aruco_cmit_txt/materials/scripts</uri>
                        <uri>model://aruco_cmit_txt/materials/textures</uri>
                        <name>aruco/marker_2_{marker_id}</name>
                    </script>
                </material>
            </visual>
"""

content += """
        </link>
    </model>
</sdf>
"""

sdf_path.write_text(content, encoding="utf-8")


materials_path = Path(
    "/home/clover/catkin_ws/src/clover/clover_simulation/models/aruco_cmit_txt/materials"
)
scripts_path = materials_path / "scripts"
textures_path = materials_path / "textures"

material_files = list(scripts_path.glob("*.material"))

if len(material_files) != 1:
    raise RuntimeError(f"Ожидался один .material файл, найдено: {len(material_files)}")

content = ""

for marker_id in range(80):
    content += f"""material aruco/marker_2_{marker_id}
{{
    technique
    {{
        pass
        {{
            texture_unit
            {{
                texture aruco_marker_2_{marker_id}.png
                filtering none
                scale 1.0 1.0
            }}
        }}
    }}
}}

"""

material_files[0].write_text(content, encoding="utf-8")


img = cv2.aruco.generateImageMarker(
    cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_250), 17, 24
)

img = cv2.copyMakeBorder(img, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=255)

cv2.imwrite(str(textures_path / "aruco_marker_2_17.png"), img)


p = Path("/home/clover/catkin_ws/src/clover/clover/launch/aruco.launch")
p.write_text(
    p.read_text()
    .replace(
        '<arg name="length" default="0.22"/>', '<arg name="length" default="0.3"/>'
    )
    .replace(
        '<arg name="aruco_map" default="false"/>',
        '<arg name="aruco_map" default="true"/>',
    )
    .replace(
        '<arg name="aruco_vpe" default="false"/>',
        '<arg name="aruco_vpe" default="true"/>',
    )
)

p = Path("/home/clover/catkin_ws/src/clover/clover/launch/clover.launch")
p.write_text(
    p.read_text().replace(
        '<arg name="aruco" default="false"/>', '<arg name="aruco" default="true"/>'
    )
)

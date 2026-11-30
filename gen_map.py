from pathlib import Path

with open("/home/clover/catkin_ws/src/clover/aruco_pose/map/map.txt", "w") as f:
    f.write("# id\tlength\tx\ty\tz\trot_z\trot_y\trot_x\n")
    for i in range(8):
        for j in range(10):
            f.write(f"{10 * i + j}\t0.3\t{float(j)}\t{float(i)}\t0\t0\t0\t0\n")


p = Path("/home/clover/catkin_ws/src/clover/clover/launch/aruco.launch")
p.write_text(p.read_text().replace('<arg name="length" default="0.22"/>', '<arg name="length" default="0.4"/>')
             .replace('''<arg name="aruco_map" default="false"/>''', '''<arg name="aruco_map" default="true"/>''')
             .replace('''<arg name="aruco_vpe" default="false"/>''', '''<arg name="aruco_vpe" default="true"/>'''))

p = Path("/home/clover/catkin_ws/src/clover/clover/launch/clover.launch")
p.write_text(p.read_text().replace('<arg name="aruco" default="false"/>', '<arg name="aruco" default="true"/>'))


path = "/home/clover/catkin_ws/src/clover/aruco_pose/map/map.txt"
content = """# id\tlength\tx\ty\tz\trot_z\trot_y\trot_x
"""

for y in range(8):
    for x in range(10):
        marker_id = y * 10 + x
        content += f"{marker_id}\t0.3\t{float(x)}\t{float(y)}\t0\t0\t0\t0\n"

with open(path, "w") as f:
    f.write(content)

print(f"Файл {path} успешно перезаписан.")


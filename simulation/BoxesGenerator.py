from pathlib import Path


class BoxesGenerator:
    COLORS = {
        "red": (1, 0, 0),
        "green": (0, 1, 0),
        "blue": (0, 0, 1),
        "yellow": (1, 1, 0),
    }

    def __init__(self, objects, models_dir):
        self.objects = objects
        self.model_dir = Path(models_dir) / "boxes"

    def generate_link(self, index, obj):
        color, shape = obj["label"].split("_")

        x, y = obj["x"], obj["y"]
        s, h = obj["s"], obj["h"]

        r, g, b = self.COLORS[color]

        if shape == "square":
            geometry = f"<box><size>{s} {s} {h}</size></box>"

        elif shape == "cylinder":
            geometry = (
                f"<cylinder><radius>{s / 2}</radius>"
                f"<length>{h}</length></cylinder>"
            )

        elif shape == "triangle":
            geometry = """
                <mesh>
                    <uri>meshes/triangle.obj</uri>
                    <scale>{s} {s} {h}</scale>
                </mesh>
            """.replace("{s}", str(s)).replace("{h}", str(h))

        else:
            raise ValueError(f"Неизвестная форма: {shape}")

        return f"""
            <link name="cargo_{index}">
                <pose>{x} {y} {h / 2} 0 0 0</pose>

                <collision name="collision_{index}">
                    <geometry>{geometry}</geometry>
                </collision>

                <visual name="visual_{index}">
                    <geometry>{geometry}</geometry>
                    <material>
                        <ambient>{r} {g} {b} 1</ambient>
                        <diffuse>{r} {g} {b} 1</diffuse>
                    </material>
                </visual>
            </link>
        """

    def generate(self):
        links = ""

        for index, obj in enumerate(self.objects.values()):
            links += self.generate_link(index, obj)

        sdf = f"""<?xml version="1.0"?>
            <sdf version="1.5">
                <model name="boxes">
                    <static>true</static>
                    {links}
                </model>
            </sdf>
        """

        (self.model_dir / "model.sdf").write_text(
            sdf,
            encoding="utf-8"
        )

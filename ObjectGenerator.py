
import random
import csv
import qrcode


class ObjectGenerator:
    SAFE_VARIANT = 0.1
    POLE_ZONE = (2.0, 4.0, 3.0, 5.0)

    COLORS = ["red", "green", "blue", "yellow"]
    SHAPES = ["square", "cylinder", "triangle"]

    ROWS = [
        (0.5, 8.5, 0.5),
        (0.5, 5.5, 1.5),
        (0.5, 5.5, 2.5),
        (0.5, 5.5, 3.5),
        (0.5, 5.5, 4.5),
        (0.5, 5.5, 5.5),
        (0.5, 8.5, 6.5),
    ]

    def __init__(self, seed, cargo_count=None, qr_count=None):
        self.seed = seed
        self.rng = random.Random(seed)

        self.cargo_count = (
            cargo_count if cargo_count is not None
            else self.rng.randint(6, 9)
        )

        self.qr_count = (
            qr_count if qr_count is not None
            else self.rng.randint(3, 6)
        )

        self.objects = []

    def generate_base_positions(self):
        positions = []

        for x_start, x_end, y in self.ROWS:
            x_count = int(round(x_end - x_start))

            for i in range(x_count + 1):
                x = x_start + i

                if (
                    self.POLE_ZONE[0] <= x <= self.POLE_ZONE[2]
                    and self.POLE_ZONE[1] <= y <= self.POLE_ZONE[3]
                ):
                    continue

                positions.append((x, y))

        return positions

    def generate_position(self, positions, occupied_cells):
        for base_x, base_y in positions:
            x = round(
                base_x + self.rng.uniform(
                    -self.SAFE_VARIANT,
                    self.SAFE_VARIANT
                ),
                3
            )

            y = round(
                base_y + self.rng.uniform(
                    -self.SAFE_VARIANT,
                    self.SAFE_VARIANT
                ),
                3
            )

            cell = (int(x), int(y))

            if cell in occupied_cells:
                continue

            occupied_cells.add(cell)
            return x, y


    def generate_cargo(self, positions, occupied_cells):
        cargo = []

        colors = self.COLORS.copy()
        shapes = self.SHAPES.copy()

        self.rng.shuffle(colors)
        self.rng.shuffle(shapes)

        for i in range(self.cargo_count):
            color = colors[i % len(colors)]
            shape = shapes[i % len(shapes)]

            size = self.rng.randint(23, 30) / 100
            height = self.rng.randint(10, 30) / 100
            x, y = self.generate_position(
                positions,
                occupied_cells
            )

            cargo.append({
                "type": "cargo",
                "label": f"{color}_{shape}",
                "x": x,
                "y": y,
                "s": size,
                "h": height
            })

        return cargo

    def generate_qr_containers(self, positions, occupied_cells):
        containers = []

        numbers = self.rng.sample(
            range(10000),
            self.qr_count
        )

        for i in range(self.qr_count):
            x, y = self.generate_position(
                positions,
                occupied_cells
            )

            size = self.rng.randint(300, 400) / 1000

            containers.append({
                "type": "qr",
                "label": f"CNT-{numbers[i]:04d}",
                "x": x,
                "y": y,
                "s": size,
                "h": 0.05
            })

        return containers

    def generate(self):
        positions = self.generate_base_positions()
        self.rng.shuffle(positions)

        occupied_cells = set()

        cargo = self.generate_cargo(
            positions,
            occupied_cells
        )

        qr_containers = self.generate_qr_containers(
            positions,
            occupied_cells
        )

        self.objects = cargo + qr_containers

        return self.objects

    def save_csv(self, output_dir="."):
        filename = f"{output_dir}/ground_truth_{self.seed}.csv"

        with open(
            filename,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.writer(file)

            writer.writerow([
                "type", "label", "x", "y", "s", "h"
            ])

            for obj in self.objects:
                writer.writerow([
                    obj["type"],
                    obj["label"],
                    obj["x"],
                    obj["y"],
                    obj["s"],
                    obj["h"]
                ])

    def print_objects(self):
        print(f"Seed: {self.seed}")
        print(f"Objects count: {len(self.objects)}")
        print("-" * 55)

        for obj in self.objects:
            print(
                f'{obj["type"]:5} | '
                f'{obj["label"]:15} | '
                f'x={obj["x"]:6.3f} | '
                f'y={obj["y"]:6.3f} | '
                f's={obj["s"]} | '
                f'h={obj["h"]}'
            )

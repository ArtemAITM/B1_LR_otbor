import argparse
from pathlib import Path

from ObjectGenerator import ObjectGenerator
from QrGenerator import QrGenerator
from BoxesGenerator import BoxesGenerator


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("seed", type=int, nargs="?", default=42)
    args = parser.parse_args()

    simulation_dir = Path(__file__).resolve().parent
    models_dir = simulation_dir / "models"

    object_generator = ObjectGenerator(seed=args.seed)
    objects = object_generator.generate()

    cargo_objects = {}
    qr_objects = {}

    for i, obj in enumerate(objects):
        if obj["type"] == "cargo":
            cargo_objects[i] = obj
        elif obj["type"] == "qr":
            qr_objects[i] = obj


    BoxesGenerator(cargo_objects, models_dir).generate()
    QrGenerator(qr_objects, models_dir).generate_model()

    object_generator.save_csv(output_dir=str(simulation_dir))

    object_generator.print_objects()


if __name__ == "__main__":
    main()
    
    
"""HealthQuant BHB screening simulation. Python 3.9+, standard library only.

Run with no arguments to refit the model and reproduce the 25 cow results.
Supply five currents in microamperes to predict one cow's blood BHB, e.g.
python3 "BHB Algorithm.py" 3.662 3.7703 3.6785 3.5854 3.6548
Use --csv results.csv to export the 25 simulated predictions to a new file.

The embedded input records match BHB Simulation.xlsx. They are synthetic.
Milk BHB for cows 04 and 21 was chosen to make one false positive per split.
These scores cannot establish real-world diagnostic performance.
The peak-current model is not a measured fixed-time milk calibration.
Use only for synthetic inputs. The assumed response is limited to 0–1 mM.
"""
import argparse
import csv
import math
from statistics import mean

# Assumed sensor model at -0.04 V vs Ag/AgCl. BHB in mM, current in microamperes.
BLANK = 2.02
SENSITIVITY = 23.21 - BLANK
MILK_CUTOFF = 0.080
BLOOD_CUTOFF = 1.2

# Cow ID, group, reference blood BHB, five currents from one milk sample.
DATA = [
    ('COW-01', 'train', 0.5102, (2.5812, 2.44, 2.7727, 2.9513, 2.6773)),
    ('COW-02', 'train', 1.6853, (4.9571, 4.9582, 4.9089, 4.9081, 4.9445)),
    ('COW-03', 'train', 0.7537, (2.8276, 2.6867, 2.6679, 2.927, 2.9043)),
    ('COW-04', 'train', 1.11, (3.8386, 3.5918, 3.8156, 3.835, 3.7342)),
    ('COW-05', 'train', 2.4895, (6.4206, 6.7367, 6.6493, 6.59, 6.5362)),
    ('COW-06', 'train', 0.4811, (2.9035, 2.9127, 3.028, 2.8601, 2.9274)),
    ('COW-07', 'train', 0.9685, (3.4297, 3.1103, 3.1654, 3.4453, 3.292)),
    ('COW-08', 'train', 1.3628, (3.8403, 3.7301, 3.6669, 3.9519, 3.5394)),
    ('COW-09', 'train', 1.7778, (4.7146, 4.6038, 4.6542, 4.4373, 4.7617)),
    ('COW-10', 'train', 0.6882, (2.8688, 2.8355, 2.8499, 2.6563, 2.8231)),
    ('COW-11', 'train', 0.6623, (2.9157, 2.8547, 2.5189, 2.8516, 2.875)),
    ('COW-12', 'train', 3.3346, (8.7332, 8.8625, 8.9969, 8.846, 8.9993)),
    ('COW-13', 'train', 0.8282, (2.7618, 2.7409, 2.8492, 2.7233, 2.6358)),
    ('COW-14', 'train', 1.5065, (4.3706, 4.3337, 4.398, 4.2386, 4.2859)),
    ('COW-15', 'train', 0.5975, (2.7746, 2.6676, 2.6976, 2.7463, 2.6389)),
    ('COW-16', 'test', 1.09, (3.6356, 3.4481, 3.6631, 3.902, 3.6795)),
    ('COW-17', 'test', 2.335, (6.6677, 6.5342, 6.5843, 6.6798, 6.6268)),
    ('COW-18', 'test', 0.7162, (2.9534, 2.9149, 2.9829, 2.8748, 2.9865)),
    ('COW-19', 'test', 0.8884, (3.1823, 2.9343, 3.0211, 3.0184, 3.0232)),
    ('COW-20', 'test', 0.6756, (3.0136, 2.8517, 2.7914, 2.7429, 2.7281)),
    ('COW-21', 'test', 1.0475, (3.8739, 3.9822, 3.8904, 3.7973, 3.8667)),
    ('COW-22', 'test', 1.4034, (3.701, 3.9106, 3.8135, 3.9594, 3.8727)),
    ('COW-23', 'test', 0.5006, (2.8582, 2.6876, 2.845, 2.7483, 2.7306)),
    ('COW-24', 'test', 2.2005, (5.8486, 6.0057, 5.884, 6.0489, 5.9031)),
    ('COW-25', 'test', 0.819, (2.9085, 2.9998, 3.2617, 3.1209, 3.0668)),
]


def milk_estimates(currents):
    if len(currents) != 5 or not all(math.isfinite(x) for x in currents):
        raise ValueError("Supply five finite current readings in microamperes.")
    if any(x < BLANK or x > BLANK + SENSITIVITY for x in currents):
        raise ValueError("Outside the assumed 0–1 mM model interval (2.02–23.21 µA).")
    return [(x - BLANK) / SENSITIVITY for x in currents]


def fit(records):
    """Least squares with the line fixed through the two screening cutoffs."""
    pairs = [(mean(milk_estimates(values)) - MILK_CUTOFF, blood - BLOOD_CUTOFF)
             for _, group, blood, values in records if group == 'train']
    denominator = sum(x*x for x, _ in pairs)
    if not denominator:
        raise ValueError("Training readings cannot determine the slope.")
    return sum(x*y for x, y in pairs) / denominator


def predict(currents, slope):
    """Only the five sensor currents and the trained slope are needed."""
    milk = mean(milk_estimates(currents))
    blood = BLOOD_CUTOFF + slope * (milk - MILK_CUTOFF)
    return milk, blood


def main():
    parser = argparse.ArgumentParser(description="Synthetic BHB screening at -0.04 V")
    parser.add_argument('currents', nargs='*', type=float, help='Five currents in µA')
    parser.add_argument('--csv', help='New CSV file for the full simulation')
    args = parser.parse_args()
    slope = fit(DATA)
    print("Targeted simulation only. Fitted slope =", round(slope, 10))
    if args.currents:
        if args.csv:
            parser.error("Use --csv without current readings to export the simulation.")
        try:
            milk, blood = predict(args.currents, slope)
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Mean milk BHB {milk:.6f} mM, predicted blood BHB {blood:.6f} mM")
        print("Screen positive" if blood >= BLOOD_CUTOFF else "Screen negative")
        return

    rows = []
    for cow, group, reference, readings in DATA:
        milk, blood = predict(readings, slope)
        error = blood - reference
        correct = (blood >= BLOOD_CUTOFF) == (reference >= BLOOD_CUTOFF)
        rows.append((cow, group, mean(readings), milk, reference, blood, error, int(correct)))
        print(f"{cow} {group:5}  reference {reference:.4f}  predicted {blood:.5f}  error {error:+.5f} mM")
    for group in ('train', 'test'):
        subset = [row for row in rows if row[1] == group]
        n = len(subset)
        hits = sum(row[-1] for row in subset)
        mae = mean(abs(row[-2]) for row in subset)
        print(f"{group} screening accuracy {hits}/{n} ({hits/n:.2%}), MAE {mae:.6f} mM")
    if args.csv:
        with open(args.csv, 'x', newline='', encoding='utf-8') as output:
            writer = csv.writer(output)
            writer.writerow(['simulated_cow', 'split', 'mean_uA', 'estimated_milk_mM',
                             'reference_blood_mM', 'predicted_blood_mM', 'error_mM', 'correct'])
            writer.writerows(rows)


if __name__ == '__main__':
    main()

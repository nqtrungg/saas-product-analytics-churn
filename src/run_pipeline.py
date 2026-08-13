from build_bi_marts import main as build_bi_marts
from build_warehouse import main as build_warehouse
from explain import main as explain
from train import main as train


if __name__ == "__main__":
    build_warehouse()
    train()
    explain()
    build_bi_marts()

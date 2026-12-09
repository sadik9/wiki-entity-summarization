from __future__ import annotations

import argparse
import logging
import os
from dotenv import load_dotenv


class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            instance = super().__call__(*args, **kwargs)
            cls._instances[cls] = instance
        return cls._instances[cls]


class Config(metaclass=SingletonMeta):
    arguments = {
        'min_valid_summary_edges': {
            'name': 'min_valid_summary_edges',
            'default': None,
            'type': int,
            'help': "Minimum number of valid summaries for a seed node (default: 5 for SUMMARY_SOURCE=wikes, as in "
                    "WikES 1.0.x; 10 for relief, RELIEF ground-truth policy §8)"
        },
        'summary_source': {
            'name': 'summary_source',
            'default': 'wikes',
            'help': "Ground truth to build the datasets from: wikes (the authors' SUMMARY edges in Neo4j) or relief "
                    "(the relief_summaries table in PostgreSQL, run RELIEF_RUN_ID)"
        },
        'relief_run_id': {
            'name': 'relief_run_id',
            'default': None,
            'help': "RELIEF run whose summaries are used when SUMMARY_SOURCE=relief"
        },
        'random_walk_depth_len': {
            'name': 'random_walk_depth_len',
            'default': 3,
            'type': int,
            'help': "Depth length of random walks (number of nodes in each ramdom walk)"
        },
        'bridges_number': {
            'name': 'bridges_number',
            'default': 5,
            'type': int,
            'help': "number of connecting path bridges between components"
        },

        'max_bridge_search_depth': {
            'name': 'max_bridge_search_depth',
            'default': 6,
            'type': int,
            'help': "Maximum path length searched when bridging components; components that cannot be connected "
                    "within it are left out instead of searching forever"
        },
        'max_threads': {
            'name': 'max_threads',
            'default': min(8, os.cpu_count() or 1),
            'type': int,
            'help': "Maximum number of threads"
        },
        'output_path': {
            'name': 'output_path',
            'default': "./data/output",
            'help': "Path to save output data"
        },
        'db_name': {
            'name': 'db_name',
            'default': 'wikies',
            'help': 'Database name'
        },
        'db_user': {
            'name': 'db_user',
            'default': 'wikies',
            'help': 'Database user'
        },
        'db_password': {
            'name': 'db_password',
            'default': 'password',
            'help': 'Database password'
        },
        'db_host': {
            'name': 'db_host',
            'default': 'localhost',
            'help': 'Database host'
        },
        'db_port': {
            'name': 'db_port',
            'default': 5432,
            'type': int,
            'help': 'Database port'
        },
        'neo4j_user': {
            'name': 'neo4j_user',
            'default': 'neo4j',
            'help': 'Neo4j user'
        },
        'neo4j_password': {
            'name': 'neo4j_password',
            'default': 'password',
            'help': 'Neo4j password'
        },
        'neo4j_host': {
            'name': 'neo4j_host',
            'default': 'localhost',
            'help': 'Neo4j host'
        },
        'neo4j_port': {
            'name': 'neo4j_port',
            'default': 7687,
            'type': int,
            'help': 'Neo4j port'
        },
    }

    positional_arguments = {
        'dataset_name': {
            'name': 'dataset_name',
            'help': 'The name of the dataset to process (required)',
            'order': 1
        },
        'min_random_walk_number': {
            'name': 'min_random_walk_number',
            'type': int,
            'help': 'Minimum number of random walks for each seed node (required)',
            'order': 2
        },
        'max_random_walk_number': {
            'name': 'max_random_walk_number',
            'type': int,
            'help': 'Maximum number of random walks for each seed node (required)',
            'order': 3
        },
        'seed_node_ids': {
            'name': 'seed_node_ids',
            # 'type': list[str],
            'help': 'Seed node ids in comma separated format (required)',
            'order': 4
        },
        'categories': {
            'name': 'categories',
            # 'type': list[str],
            'help': 'Seed node categories in comma separated format (optional)',
            'order': 5
        }
    }

    def __init__(self):
        load_dotenv()  # Load environment variables from .env file
        self.parser = argparse.ArgumentParser()
        for k, v in self.arguments.items():
            default = os.getenv(v['name'].upper(), v['default'])
            arg_type = v['type'] if 'type' in v else str
            self.parser.add_argument(f"--{v['name']}", type=arg_type, default=default, help=v['help'])

        for k, v in sorted(self.positional_arguments.items(), key=lambda item: item[1]['order']):
            arg_type = v['type'] if 'type' in v else str
            if arg_type is list[str]:
                self.parser.add_argument(
                    f"{v['name']}",
                    type=arg_type,
                    nargs='?',
                    help=v['help']
                )
            else:
                self.parser.add_argument(f"{v['name']}", type=arg_type, nargs='?', help=v['help'])

        self.args = self.parser.parse_args()
        if self.args.summary_source not in ('wikes', 'relief'):
            self.parser.error(f"SUMMARY_SOURCE must be wikes or relief, not {self.args.summary_source!r}")
        if self.args.summary_source == 'relief' and not self.args.relief_run_id:
            self.parser.error("SUMMARY_SOURCE=relief needs RELIEF_RUN_ID (a run_id in relief_summaries)")
        if self.args.summary_source == 'relief' and (self.args.min_valid_summary_edges or 10) < 10:
            logging.getLogger(__name__).warning(
                f"MIN_VALID_SUMMARY_EDGES={self.args.min_valid_summary_edges} with SUMMARY_SOURCE=relief: the RELIEF "
                f"policy (§8) drops roots below 10 summaries")

    @property
    def min_valid_summary_edges(self) -> int:
        if self.args.min_valid_summary_edges is not None:
            return self.args.min_valid_summary_edges
        return 10 if self.summary_source == 'relief' else 5

    @property
    def summary_source(self) -> str:
        return self.args.summary_source

    @property
    def relief_run_id(self) -> str | None:
        return self.args.relief_run_id

    @property
    def random_walk_depth_len(self) -> int:
        return self.args.random_walk_depth_len

    @property
    def bridges_number(self) -> int:
        return self.args.bridges_number

    @property
    def max_bridge_search_depth(self) -> int:
        return self.args.max_bridge_search_depth

    @property
    def max_threads(self) -> int:
        return self.args.max_threads

    @property
    def output_path(self) -> str:
        os.makedirs(self.args.output_path, exist_ok=True)
        return self.args.output_path

    @property
    def db_name(self) -> str:
        return self.args.db_name

    @property
    def db_user(self) -> str:
        return self.args.db_user

    @property
    def db_password(self) -> str:
        return self.args.db_password

    @property
    def db_host(self) -> str:
        return self.args.db_host

    @property
    def db_port(self) -> int:
        return self.args.db_port

    @property
    def neo4j_port(self) -> int:
        return self.args.neo4j_port

    @property
    def neo4j_user(self) -> str:
        return self.args.neo4j_user

    @property
    def neo4j_password(self) -> str:
        return self.args.neo4j_password

    @property
    def neo4j_host(self) -> str:
        return self.args.neo4j_host

    @property
    def dataset_name(self) -> str | None:
        return None if not hasattr(self.args, 'dataset_name') else self.args.dataset_name

    @property
    def min_random_walk_number(self) -> int | None:
        return None if not hasattr(self.args, 'min_random_walk_number') else self.args.min_random_walk_number

    @property
    def max_random_walk_number(self) -> int | None:
        return None if not hasattr(self.args, 'max_random_walk_number') else self.args.max_random_walk_number

    @property
    def seed_node_ids(self) -> list[str] | None:
        # argparse always sets optional positionals (to None), so hasattr() is not enough
        if not getattr(self.args, 'seed_node_ids', None):
            return None
        return [seed_node.strip() for seed_node in self.args.seed_node_ids.split(',')]

    @property
    def categories(self) -> list[str] | None:
        if not getattr(self.args, 'categories', None):
            return None
        return [category.strip() for category in self.args.categories.split(',')]

    def neo4j_uri(self) -> str:
        return f"bolt://{self.neo4j_host}:{self.neo4j_port}"

    def neo4j_auth(self) -> tuple[str, str]:
        return self.neo4j_user, self.neo4j_password

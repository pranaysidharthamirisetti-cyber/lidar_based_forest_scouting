from setuptools import find_packages, setup

package_name = 'forest_scouting_core'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    package_data={'': ['py.typed']},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='pranaysidharthamirisetti-cyber',
    maintainer_email='pranaysidharthamirisetti@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        "console_scripts": ["scout_dispatcher_node = forest_scouting_core.scout_dispatcher_node:main",
"feedback_updater_node = forest_scouting_core.feedback_updater_node:main",
            "sector_scorer_node = forest_scouting_core.sector_scorer_node:main",
        ],
    },
)

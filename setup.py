from setuptools import find_packages, setup

package_name = 'stuck_detector'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Nanami Ishikawa',
    maintainer_email='n6277377@gmail.com',
    description='Detect when a mobile robot is commanded to move but does not move',
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'stuck_detector = stuck_detector.stuck_detector:main',
        ],
    },
)

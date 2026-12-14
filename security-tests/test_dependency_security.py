"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import xml.etree.ElementTree as ET
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def maven(path, key):
    project = ET.parse(ROOT / path)
    if key.endswith(".version"):
        return [node.text.strip() for node in project.findall(f".//{{*}}properties/{{*}}{key}")]
    return [dep.findtext("{*}version").strip()
            for dep in project.findall(".//{*}dependency")
            if dep.findtext("{*}artifactId") == key and dep.findtext("{*}version")]


class DependencySecurity(unittest.TestCase):
    def test_log4j_version(self):
        values = maven("pom.xml", "log4j.version")
        self.assertTrue(values, "Missing  log4j.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.25.4"))

    def test_junit_version(self):
        values = maven("pom.xml", "junit.version")
        self.assertTrue(values, "Missing  junit.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.13.2"))

    def test_httpclient_version(self):
        values = maven("pom.xml", "httpclient.version")
        self.assertTrue(values, "Missing  httpclient.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.5.14"))

    def test_commons_io_version(self):
        values = maven("pom.xml", "commons-io.version")
        self.assertTrue(values, "Missing  commons-io.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.14.0"))

    def test_thrift_version(self):
        values = maven("pom.xml", "thrift.version")
        self.assertTrue(values, "Missing  thrift.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("0.24.0"))

    def test_calcite_version(self):
        values = maven("pom.xml", "calcite.version")
        self.assertTrue(values, "Missing  calcite.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("1.32.0"))

    def test_snakeyaml_version(self):
        values = maven("pom.xml", "snakeyaml.version")
        self.assertTrue(values, "Missing  snakeyaml.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.2"))

    def test_calcite_core(self):
        values = maven("external/storm-hive/pom.xml", "calcite-core")
        self.assertTrue(values, "Missing  calcite-core")
        for value in values:
            self.assertGreaterEqual(version(value), version("1.32.0"))

    def test_libthrift(self):
        values = maven("external/storm-hive/pom.xml", "libthrift")
        self.assertTrue(values, "Missing  libthrift")
        for value in values:
            self.assertGreaterEqual(version(value), version("0.24.0"))

    def test_log4j_core(self):
        values = maven("examples/storm-mqtt-examples/pom.xml", "log4j-core")
        self.assertTrue(values, "Missing  log4j-core")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.25.4"))

    def test_log4j_slf4j_impl(self):
        values = maven("examples/storm-mqtt-examples/pom.xml", "log4j-slf4j-impl")
        self.assertTrue(values, "Missing  log4j-slf4j-impl")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.25.4"))

    def test_httpclient(self):
        values = maven("external/storm-opentsdb/pom.xml", "httpclient")
        self.assertTrue(values, "Missing  httpclient")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.5.14"))

    def test_commons_io(self):
        values = maven("external/storm-solr/pom.xml", "commons-io")
        self.assertTrue(values, "Missing  commons-io")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.14.0"))

    def test_junit(self):
        values = maven("external/storm-jms/core/pom.xml", "junit")
        self.assertTrue(values, "Missing  junit")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.13.2"))

    def test_commons_collections(self):
        values = maven("examples/storm-starter/pom.xml", "commons-collections")
        self.assertTrue(values, "Missing  commons-collections")
        for value in values:
            self.assertGreaterEqual(version(value), version("3.2.2"))

    def test_guava_jre(self):
        values = maven("pom.xml", "guava.version")
        self.assertTrue(values)
        for value in values:
            self.assertTrue(value.endswith("-jre"))
            self.assertGreaterEqual(version(value[:-4]), (33, 8, 0))

    def test_jackson_runtime(self):
        values = maven("pom.xml", "jackson.version")
        self.assertTrue(values)
        for value in values:
            release = version(value)
            self.assertGreaterEqual(release, (2, 18, 11))
            self.assertFalse((2, 19) <= release < (2, 21, 7))
            self.assertFalse((2, 22) <= release < (2, 22, 3))
        for module in ("jackson-databind", "jackson-core"):
            self.assertEqual(maven("pom.xml", module), ["${jackson.version}"])

    def test_mqtt_broker_and_storage(self):
        path = "examples/storm-mqtt-examples/pom.xml"
        broker = maven(path, "activemq-broker")
        self.assertTrue(broker)
        for value in broker:
            release = version(value)
            self.assertGreaterEqual(release, (5, 19, 8))
            self.assertFalse((6, 0) <= release < (6, 2, 7))
        for module in ("activemq-mqtt", "activemq-kahadb-store"):
            self.assertEqual(maven(path, module), broker)


if __name__ == "__main__":
    unittest.main()

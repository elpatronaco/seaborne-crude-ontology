# Validating with OOPS!

[OOPS!](https://github.com/oeg-upm/OOPS) (pitfall scanner) only accepts RDF/XML and cannot resolve the `w3id.org` imports, so merge the modules first.

```bash
.venv/bin/python scripts/merge_for_oops.py
```

## Run OOPS locally

Source: <https://github.com/oeg-upm/OOPS>. Needs Java 21, Maven, Docker.

```bash
git clone https://github.com/oeg-upm/OOPS.git && cd OOPS
mvn package -Dmaven.test.skip=true
docker run -d --name oops-tomcat -p 8080:8080 \
  -v "$PWD/target/oops-0.3.0-SNAPSHOT.war:/usr/local/tomcat/webapps/oops.war:ro" \
  tomcat:10.1-jdk21-temurin
```

## Scan

Through the webapp, open <http://localhost:8080/oops/> and paste `merged.rdf`.

Caveats:

- Pitfall P06 crashes in OOPS (`ConcurrentModificationException`), so the request excludes it: it is not evaluated.


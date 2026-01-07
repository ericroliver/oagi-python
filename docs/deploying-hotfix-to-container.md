
# deploy to local container
```
COPY /Users/eo/code/oagi-python/dist/oagi_core-0.13.1-py3-none-any.whl /tmp/
RUN pip3 install --break-system-packages /tmp/oagi_core-0.13.1-py3-none-any.whl && rm /tmp/oagi_core-0.13.1-py3-none-any.whl
```

```
docker cp dist/oagi_core-0.13.1-py3-none-any.whl calypso-desktop:/tmp/
docker exec calypso-desktop pip3 install --break-system-packages --force-reinstall /tmp/oagi_core-0.13.1-py3-none-any.whl
```

# deploy to remote container
```sh
cd /Users/eo/code/oagi-python
python -m build --wheel
scp dist/oagi_core-0.13.1-py3-none-any.whl proto.dpsol.com:/tmp/
ssh proto.dpsol.com "docker cp '/tmp/oagi_core-0.13.1-py3-none-any.whl' calypso-desktop:/tmp/ && \
                      docker exec calypso-desktop pip3 install --break-system-packages --force-reinstall /tmp/oagi_core-0.13.1-py3-none-any.whl"
```
# Building and Deploying the Wait Action Fix

## Step 1: Install Build Tools
```bash
# Install the build module
pip install build

# Or if using uv (which appears to be in this project)
uv pip install build
```

## Step 2: Build the Wheel Package
```bash
cd /Users/eo/code/oagi-python
python -m build --wheel

# This will create a .whl file in the dist/ directory
# Output will be something like: dist/oagi_core-X.Y.Z-py3-none-any.whl
```

## Step 3: Update Your Container

### Option A: Mount the dist directory and install from there
Add this to your docker-compose.yml or run command:
```yaml
volumes:
  - /Users/eo/code/oagi-python/dist:/tmp/oagi-dist:ro
```

Then in your Dockerfile or entrypoint:
```bash
pip3 install --break-system-packages --force-reinstall /tmp/oagi-dist/oagi_core-*.whl
```

### Option B: Copy wheel into Dockerfile context
If your Dockerfile is in a different project:
```dockerfile
# Copy the wheel from your build location
COPY /path/to/oagi-python/dist/oagi_core-*.whl /tmp/
RUN pip3 install --break-system-packages --force-reinstall /tmp/oagi_core-*.whl && \
    rm /tmp/oagi_core-*.whl && \
    pip3 cache purge
```

### Option C: Install directly in running container (for quick testing)
```bash
# Copy wheel to running container
docker cp /Users/eo/code/oagi-python/dist/oagi_core-*.whl <container-name>:/tmp/

# Install in container
docker exec <container-name> pip3 install --break-system-packages --force-reinstall /tmp/oagi_core-*.whl

# Clean up
docker exec <container-name> rm /tmp/oagi_core-*.whl
```

## Verification
After updating, verify the fix is working:
```bash
docker exec <container-name> python3 -c "
from oagi.handler.pyautogui_action_handler import PyautoguiActionHandler
from oagi.types import Action, ActionType
import inspect
print('Checking wait action implementation...')
source = inspect.getsource(PyautoguiActionHandler)
if 'duration_ms = int(arg)' in source:
    print('✓ Wait action fix is present!')
else:
    print('✗ Wait action fix is NOT present')
"
```

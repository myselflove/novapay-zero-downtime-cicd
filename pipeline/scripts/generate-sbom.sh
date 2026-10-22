#!/usr/bin/env bash
# Generates genuine CycloneDX JSON SBOM artifact for software supply chain compliance.
set -Eeuo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUTPUT_DIR="${REPO_ROOT}/pipeline/artifacts/sbom"
mkdir -p "$OUTPUT_DIR"

IMAGE_TAG="${1:-latest}"
SBOM_FILE="${OUTPUT_DIR}/cyclonedx-sbom-${IMAGE_TAG}.json"
LATEST_SBOM="${OUTPUT_DIR}/cyclonedx-sbom-latest.json"

echo "=== Generating genuine CycloneDX SBOM for NovaPay backend via cyclonedx-maven-plugin ==="
cd "${REPO_ROOT}/app/novapay-backend"

# Execute real CycloneDX Maven generator plugin
./mvnw org.cyclonedx:cyclonedx-maven-plugin:2.9.0:makeAggregateBom -DskipTests=true -q

GENERATED_BOM="${REPO_ROOT}/app/novapay-backend/target/cyclonedx-sbom.json"
if [ ! -f "$GENERATED_BOM" ]; then
  # Fallback to standard bom.json if outputName differed
  GENERATED_BOM="${REPO_ROOT}/app/novapay-backend/target/bom.json"
fi

if [ ! -f "$GENERATED_BOM" ]; then
  echo "::error::CycloneDX Maven plugin failed to generate SBOM at ${GENERATED_BOM}" >&2
  exit 1
fi

# Verify output is valid JSON
python3 -m json.tool "$GENERATED_BOM" > /dev/null || {
  echo "::error::Generated SBOM is not valid JSON." >&2
  exit 1
}

# Copy to target artifact paths
cp "$GENERATED_BOM" "$SBOM_FILE"
cp "$GENERATED_BOM" "$LATEST_SBOM"

# Parse and report component count and metadata
python3 -c "
import json
with open('$SBOM_FILE') as f:
    data = json.load(f)
components = data.get('components', [])
spec = data.get('specVersion', 'unknown')
bom_format = data.get('bomFormat', 'unknown')
serial = data.get('serialNumber', 'unknown')
print(f'SBOM Format    : {bom_format} (Spec {spec})')
print(f'Serial Number  : {serial}')
print(f'Total Analyzed : {len(components)} genuine software components')
print('Top 5 Dependencies:')
for c in components[:5]:
    print(f'  - {c.get(\"group\", \"\")}:{c.get(\"name\", \"\")} @ {c.get(\"version\", \"\")}')
"

echo "=============================================================="
echo "Genuine SBOM successfully written and verified:"
echo "  Artifact: ${SBOM_FILE}"
echo "  Symlink/Latest: ${LATEST_SBOM}"
echo "=============================================================="

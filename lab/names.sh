# Run with: source names.sh
# Reads the names AWS gave to your resources, and saves the three that the page needs.
# The second stack exists only if you do the optional Knowledge Base step.
for STACK in brackenhall-assistant brackenhall-knowledge; do
  for pair in $(aws cloudformation describe-stacks --stack-name "$STACK" \
    --query "Stacks[0].Outputs[].join('=', [OutputKey, OutputValue])" --output text 2>/dev/null); do
    export "$pair"
  done
done
if [ -z "$API" ]; then
  echo "No names found. Are you signed in, and is the stack called brackenhall-assistant?"
else
  printf '{"api": "%s", "client": "%s", "region": "%s"}\n' "$API" "$CLIENT" "${POOL%%_*}" > web/config.json
  echo "API is $API"
fi

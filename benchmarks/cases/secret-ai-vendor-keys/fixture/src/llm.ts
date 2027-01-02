const anthropic = await fetch(url, { headers: { "x-api-key": `{{AKOS_TEST_ANTHROPIC_API_KEY}}` } });

const openai = await fetch(url, { headers: { Authorization: "Bearer {{AKOS_TEST_OPENAI_API_KEY}}" } });

// A hyphenated identifier that starts with sk- is not a key.
const skeleton = "sk-loading-placeholder-card-with-three-rows-and-avatar";

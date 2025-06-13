// Simple voice AI integration - routes directly to ElevenLabs agent

// Function to start interview (called by button)
function startVoiceInterview() {
    // Open ElevenLabs agent directly in a new tab
    const elevenLabsUrl = 'https://elevenlabs.io/app/talk-to?agent_id=agent_01jxhr768geemvxs0sdhtwatk6';
    window.open(elevenLabsUrl, '_blank');
}

// No initialization needed - the button works immediately
console.log('Voice AI: Ready to route to ElevenLabs agent'); 
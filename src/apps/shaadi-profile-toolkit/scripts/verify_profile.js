const fs = require('fs');
const path = require('path');

const token = process.env.SHAADI_ACCESS_TOKEN || 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|';
const appKey = process.env.SHAADI_APP_KEY || '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564';
const memberId = process.env.SHAADI_MEMBER_ID || 'MSHj5543545';

const fieldsets = ['trait', 'family', 'location', 'profession', 'interests_and_more', 'origin', 'astro'];

async function verify() {
  console.log(`Checking profile status for ${memberId}...`);
  const url = `https://user-api.shaadi.com/user/v1/profiles/${memberId}?options=` + encodeURIComponent(JSON.stringify({profile: {fieldset: fieldsets}}));
  
  const res = await fetch(url, {
    headers: {
      'X-App-Key': appKey,
      'X-Platform': 'web',
      'X-Access-Token': token,
      'User-Agent': 'Mozilla/5.0'
    }
  });

  if (!res.ok) {
    console.error(`HTTP Error: ${res.status} ${res.statusText}`);
    return;
  }

  const d = await res.json();
  const p = d.data[0];

  console.log('\n=== LIVE PROFILE VERIFICATION ===');
  console.log('• City:', p.location.city, '| District:', p.location.district, '| State:', p.location.state);
  console.log('• Native Place:', p.origin.native_place);
  console.log('• Profession:', p.profession.occupation, '| Income:', p.profession.income);
  console.log('• Family About:', p.family.about);
  console.log('• Hobbies:', p.interests_and_more.hobbies.join(', '));
  console.log('• Languages:', p.interests_and_more.can_speak.join(', '));
  console.log('• Sports:', p.interests_and_more.sports.join(', '));
  console.log('• Bio Length:', p.trait.about_me.length, 'characters');
  console.log('\nProfile successfully verified!');
}

verify().catch(console.error);

document.addEventListener('DOMContentLoaded', () => {
  const panel=document.querySelector('[data-nickname-game]');
  if (!panel) return;
  const game=panel.dataset.nicknameGame;
  const sets={
    minecraft:{max:16,words:{
      adventure:[['Misty','Frost','Stone','River','Cloud','Swift','Silver','Amber','Quiet','Iron','Wild','Moon','Star','Blue','Green','Shadow'],['Fox','Wolf','Sokil','Miner','Craft','Oak','Pine','Peak','Trail','Dawn','Kozak','Falcon','Cave','Maple','Scout','Spark']],
      space:[['Nova','Orbit','Comet','Lunar','Solar','Nebula','Astro','Cosmo','Meteor','Stellar','Galaxy','Pixel'],['Drift','Rider','Beam','Dust','Scout','Pilot','Star','Moon','Spark','Wave','Echo','Ray']],
      nature:[['Pine','Moss','River','Snow','Fern','Cedar','Birch','Leaf','Wind','Forest','Maple','Dew'],['Fox','Owl','Wolf','Oak','Trail','Stone','Glow','Sokil','Dawn','Rain','Bloom','Peak']]}}
    ,roblox:{max:20,words:{
      adventure:[['Nova','Lucky','Sunny','Cosmic','Dream','Bright','Velvet','Tiny','Swift','Mellow','Amber','Kozak'],['Quest','Breeze','Orbit','Spark','Scout','Dancer','Pilot','Comet','Rider','Garden','Echo','Bloom']],
      space:[['Star','Luna','Orbit','Nebula','Cosmo','Nova','Astro','Meteor','Galaxy','Solar','Pixel','Moon'],['Dancer','Whisper','Runner','Glow','Scout','Spark','Rider','Pilot','Bloom','Dream','Wave','Echo']],
      nature:[['Moss','Pine','River','Cedar','Sunny','Fern','Maple','Forest','Silver','Cloud','Dew','Birch'],['Bloom','Owl','Fox','Breeze','Garden','Trail','Wave','Spark','Leaf','Song','Glow','Dawn']]}}
  };
  const config=sets[game];
  if (!config) return;
  const select=panel.querySelector('#nickname-theme');
  const results=panel.querySelector('#nickname-results');
  const status=panel.querySelector('#nickname-status');
  const random=max=>{
    if (window.crypto?.getRandomValues) {
      const value=new Uint32Array(1);window.crypto.getRandomValues(value);
      return value[0]%max;
    }
    return Math.floor(Math.random()*max);
  };
  const choose=items=>items[random(items.length)];
  function generate(){
    const [first,last]=config.words[select.value];
    const names=new Set();
    let attempts=0;
    while(names.size<12 && attempts<200){
      attempts++;
      const suffix=random(4)===0?String(10+random(90)):'';
      const name=choose(first)+choose(last)+suffix;
      if(name.length>=3 && name.length<=config.max && /^[A-Za-z0-9]+$/.test(name))names.add(name);
    }
    results.replaceChildren(...[...names].map(name=>{
      const item=document.createElement('li');
      const text=document.createElement('strong');text.textContent=name;
      const button=document.createElement('button');button.type='button';button.className='nick-copy';button.textContent='Копіювати';button.setAttribute('aria-label',`Скопіювати нікнейм ${name}`);
      button.dataset.copy=name;item.append(text,button);return item;
    }));
    status.textContent='Створено 12 варіантів. Доступність імені перевірте у грі.';
  }
  panel.querySelector('#nickname-generate').addEventListener('click',generate);
  select.addEventListener('change',generate);
  results.addEventListener('click',async event=>{
    const button=event.target.closest('button[data-copy]');
    if(!button)return;
    try{await navigator.clipboard.writeText(button.dataset.copy);status.textContent=`Скопійовано: ${button.dataset.copy}`;}
    catch{status.textContent='Копіювання недоступне. Натисніть і утримуйте нікнейм, щоб скопіювати його вручну.';}
  });
  generate();
});

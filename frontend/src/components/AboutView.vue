<script setup>
import { ArrowRight } from 'lucide-vue-next'
import photo from '../assets/me_and_horse.jpeg'
import { goTo } from '../state'
</script>

<template>
  <article class="about">
    <h1>About EquiNutr</h1>

    <section aria-labelledby="why-built">
      <h2 id="why-built">Why I built it</h2>
      <p>
        I've loved horses for as long as I can remember and have spent most of my life around
        them. At Sveriges Ridgymnasium, a Swedish upper secondary school specialising in
        equestrian studies, I learned how to calculate feed rations. I found it really
        interesting, but also slow and tedious. Every calculation was done by hand, and then I had
        to search for suitable concentrates on my own. When I started learning programming, I
        realised I could build an app that does all of that work, so I built EquiNutr.
      </p>
    </section>

    <section aria-labelledby="why-calculate">
      <h2 id="why-calculate">Why calculate instead of feeding by feel?</h2>
      <p>
        <strong>Hay varies more than you can see.</strong> Two batches that look and smell the
        same can differ a lot in nutrients. In a study of 124 forage samples from Swedish and
        Norwegian farms, manganese ranged from 12 to 364 mg per kg dry matter, and copper from
        1.8 to 11. Only a hay analysis tells you what your hay actually contains.
      </p>
      <p>
        <strong>Some problems don't show until they're serious.</strong> You can see whether a
        horse gains or loses weight, so energy can be adjusted by eye over time. Minerals are
        different. A horse can lack copper, zinc or selenium for a long time without visible
        signs, and too little or too much calcium in relation to phosphorus affects the
        skeleton. In the example on the start page, the hay covers only about a quarter of the
        horse's copper needs, and nothing about the horse would reveal that.
      </p>
      <p>
        <strong>Feeding by feel often means feeding too much.</strong> It's easy to add an extra
        scoop "to be safe". Too much energy leads to overweight, which increases the risk of
        laminitis and metabolic problems, while the minerals that were actually missing still
        aren't covered.
      </p>
      <p>
        <strong>A calculation gives you a starting point you can check.</strong> You know what
        the horse needs, what the hay provides, and exactly what to add. Then you adjust from how
        your horse responds, instead of guessing from the beginning.
      </p>
    </section>

    <section aria-labelledby="how">
      <h2 id="how">How it works</h2>
      <p>
        <strong>It reads your hay analysis.</strong> EquiNutr reads the lab report, whether it's a
        PDF, a scan or a photo, using OCR (text recognition). Every value is then checked three
        ways: is it missing, is it within the range found in real Swedish forage, and do the
        report's two columns (per kg feed and per kg dry matter) agree with each other? Anything
        that looks wrong is marked for you to check against the report. Nothing is used until it
        looks right.
      </p>
      <p>
        <strong>It calculates the requirements.</strong> Your horse's needs for energy, protein
        and minerals are calculated from its weight, build and work, following SLU's feeding
        recommendations.
      </p>
      <p>
        <strong>It finds the ration.</strong> Linear programming finds the amount of hay and the
        smallest practical combination of feeds that covers those needs. It keeps the
        calcium-to-phosphorus ratio right and the meal sizes realistic.
      </p>
    </section>

    <section aria-labelledby="sources">
      <h2 id="sources">Sources</h2>
      <ul class="list">
        <li>
          Jansson, A. (2013).
          <a
            href="https://pub.epsilon.slu.se/37156/1/jansson-a-20250516.pdf"
            target="_blank"
            rel="noopener"
            lang="sv"
            ><i>Utfodringsrekommendationer för häst</i></a
          >. Sveriges lantbruksuniversitet (SLU).
        </li>
        <li>SLU's feed tables, for the nutrient content of the concentrates.</li>
        <li>
          Müller, C. (2015, updated 2022).
          <a
            href="https://hastsverige.se/utfodring-och-miljo/grovfoder/mineraler-i-grovfoder/"
            target="_blank"
            rel="noopener"
            lang="sv"
            ><i>Mineraler i grovfoder</i></a
          >. HästSverige (SLU &amp; SVA). Used for the normal ranges of minerals in hay, and for
          typical values when a report has none.
        </li>
      </ul>
    </section>

    <section aria-labelledby="limits">
      <h2 id="limits">Limitations</h2>
      <ul class="list">
        <li>
          Reading a report is never perfect: a 6 can be read as an 8. That's why every value is
          shown for you to check.
        </li>
        <li>
          Mineral feeds aren't part of the calculation yet. If copper, zinc or selenium isn't
          covered, EquiNutr tells you to add one, but it can't calculate it for you yet.
        </li>
        <li>
          EquiNutr is a tool for planning and learning. It doesn't replace a vet or a feeding
          advisor, especially for horses with medical conditions or special needs.
        </li>
      </ul>
    </section>

    <section class="author" aria-labelledby="me">
      <img
        class="photo"
        :src="photo"
        width="360"
        height="480"
        alt="Saga in a riding helmet, leaning forward on a grey horse in a field of tall dry grass under a clear blue sky"
      />
      <div>
        <h2 id="me">About me</h2>
        <p>
          I'm Saga Rennemo, a student in Software Engineering and Management at the University of
          Gothenburg.
        </p>
        <p>
          The code is on GitHub:
          <a
            href="https://github.com/sagarennemo/Equine-Nutrition-Calculator"
            target="_blank"
            rel="noopener"
            >github.com/sagarennemo/Equine-Nutrition-Calculator</a
          >
        </p>
      </div>
    </section>

    <div class="close">
      <button class="btn btn-primary" type="button" @click="goTo('hay')">
        Start with your hay analysis
        <ArrowRight :size="18" aria-hidden="true" />
      </button>
    </div>
  </article>
</template>

<style scoped>
.about {
  max-width: calc(40rem + 2 * var(--page-pad));
  margin: 0 auto;
  padding: 4rem var(--page-pad) 5rem;
}

h1 {
  font-size: clamp(2.4rem, 4.5vw, 3.4rem);
  margin-bottom: 1rem;
}

section {
  margin-top: 3.25rem;
}

h2 {
  font-size: 1.6rem;
  margin-bottom: 1rem;
}

p,
.list li {
  color: var(--ink-soft);
  line-height: 1.7;
}

p + p {
  margin-top: 1rem;
}

strong {
  font-weight: 500;
  color: var(--ink);
}

.list {
  padding-left: 1.25rem;
  display: grid;
  gap: 0.75rem;
}

.list li::marker {
  color: var(--sage);
}

.author {
  display: grid;
  grid-template-columns: 13rem minmax(0, 1fr);
  gap: 2.25rem;
  align-items: start;
  padding-top: 3.25rem;
  border-top: 1px solid var(--cream-dark);
}

.photo {
  display: block;
  width: 100%;
  height: auto;
  border-radius: var(--radius);
}

.author a {
  overflow-wrap: anywhere;
}

.close {
  margin-top: 3.5rem;
  padding-top: 2.5rem;
  border-top: 1px solid var(--cream-dark);
}

@media (max-width: 640px) {
  .author {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }

  .photo {
    max-width: 15rem;
  }

  .close .btn {
    width: 100%;
  }
}
</style>

<script>
  import { getFlag } from '$lib/utils';
  import { page } from '$app/stores';
  import { Button } from "flowbite-svelte";
  import { FeaturedPages, FeaturedPagesFooter, PagePreview, InfoBox, PagesGrid, Input, PageCarousel } from '$ui';
  import { onMount } from 'svelte';
  import NewsletterForm from '$widgets/NewsletterForm.svelte';
  import { PageMeta } from '$components/layout';

  import OldHome from '$components/layout/OldHome.svelte';

  let cityBackground;
  let animationId;

  const ourWork = [
    {
      url: '/deepfake-sandbox',
      title: 'Demo: Deepfake Sandbox',
      subtitle: 'Create a deepfake image of yourself in 5 seconds, and explore the societal implications of deepfakes and AI.',
      banner: 'https://deepfake.civai.org/assets/example-deepfake.jpg'
    },
    {
      url: '/cyber-demos',
      title: 'Demo: AI-Powered Cyber Attacks',
      subtitle: 'See the impact of AI on cybersecurity, from hyper-personalized phishing emails to instant deepfakes.',
      banner: '/assets/banners/cyber-banner.jpg'
    },
    {
      url: '/p/subordinate',
      title: 'Demo: Subordinate Game',
      subtitle: 'Explore the dynamics of AI and human workers, balancing profit and safety in a simulated system.',
      banner: '/assets/banners/cyber-banner.jpg'
    },
    {
      url: 'https://newsletter.civai.org/archive/introducing-civais-deepfake-sandbox/',
      title: 'Subscribe to Our Newsletter',
      subtitle: "In recent news: OpenAI's new image generation AI, California's executive order, a deepfake scam on TikTok.",
      banner: '/assets/banners/mona-lisa.jpg'
    },
  ];
</script>

<PageMeta />

<div class="flex flex-col w-full">
  <div class="flex-grow w-full">
    <div class="w-full px-3 pt-[3rem] pb-4 { getFlag('oldLayout') ? 'sm:pt-44 sm:pb-24' : 'sm:pt-[4.0rem] sm:pb-20' } text-center">

      <h1 class="mb-4 sm:mb-6 mx-auto max-w-3xl text-[2.1rem] md:text-[2.75rem] lg:text-[3.25rem] underline decoration-civ-red leading-normal text-primary-700 font-assistant">
        Building public understanding of AI
        <span>capabilities&nbsp;and&nbsp;dangers</span>
      </h1>
      <div class="mb-4 text-base sm:text-xl text-primary-700 font-assistant relative">
        CivAI is an independent nonprofit based in California

        <div class="absolute z-10 flex w-full bottom-[-5rem]">
          <div class="mx-auto">
            <Button
              href="/about"
              color="light"
              class="mr-2 border-2 border-primary-700 rounded-full text-base py-2 px-[1.3rem]"
            >
              Learn about us
            </Button>
            <Button
              href="/explore/all"
              color="light"
              class="ml-2 border-2 border-primary-700 rounded-full text-base py-2 px-[1.3rem] bg-primary-700 text-white hover:bg-primary-800 hover:border-primary-800"
            >
              View our work <span class="ml-2" style="display: inline-block; transform: translateY(1px);">→</span>
            </Button>
          </div>
        </div>
      </div>

    </div>
    <div class="relative w-full h-52 overflow-hidden { getFlag('oldLayout') ? '' : 'border-b-[4px] border-civ-red' }">
      <div
        bind:this={cityBackground}
        class="city-background absolute inset-0 w-[200%] h-full bg-repeat-x bg-cover"
        style="background-image: url('/assets/city-background.svg');"
      ></div>
      <div
        class="city-foreground absolute inset-0 w-full h-full bg-no-repeat bg-bottom bg-contain"
        style="background-image: url('/assets/city-foreground.svg');"
      ></div>
      <div class="absolute inset-0 bg-gradient-to-b from-white via-transparent to-transparent pointer-events-none"></div>
    </div>

    {#if getFlag('oldLayout')}
      <OldHome />
    {:else}
      <div class="w-full">

        <div class="hidden w-full px-4 py-16  relative flex flex-col">
          <div class="w-full mx-auto mb-9 font-assistant text-center sm:text-left flex flex-col justify-center">
            <div class="max-w-5xl mx-auto mt-4">
              <h1 class="inline text-5xl mb-6 text-primary-700 font-assistant">Our Mission</h1>
              <div class="text-lg 2xl:text-xl sm:text-lg leading mt-3 text-left text-gray-900">
                (placeholder) Explore our interactive demonstrations that showcase AI capabilities and their corresponding risks. Through hands-on experience, understand both the transformative potential and critical challenges of advancing AI systems
              </div>
            </div>
          </div>
        </div>

        <div class=" w-full px-4 py-20 relative flex">
          <div class="max-w-7xl mx-auto flex">
            <div class="w-full flex flex-col md:flex-row items-center justify-around">
              <div class="w-full md:w-1/2">
                <p class="text-4xl text-primary-700 font-assistant">
                  Lorem ipsum dolor sit amet, consectetur adipiscing elit.

                </p>
                <p class="text-xl text-primary-700 font-assistant mt-4">
                  Society will soon have to make tough decisions about how to handle AI. At CivAI, we believe that direct experience with AI is crucial for making those decisions well.
                </p>
              </div>
              <div class="w-full max-w-96 text-right">
                <!-- Some image or something -->
                <img src="/assets/side-image.png" class="w-[20rem]" />
              </div>
            </div>
          </div>
        </div>

        <div class="hidden w-full px-6 pt-10 pb-14 relative flex flex-col bg-primary-700" style="background: hsl(209 64% 22%)">
          <h2 class="text-4xl text-white font-medium mb-10 text-center font-assistant">
            <span class="border-b-2 border-civ-red px-4" >Recent Work</span>
          </h2>
          <div class="max-w-8xl mx-auto">
            <div class="w-full relative flex flex-col">
              <FeaturedPages />
              <!-- <PageCarousel fadeColor="#14395c" /> -->
              <!-- <PagesGrid pages={$page.data.featuredPages.slice(0, 5)} class="max-w-5xl mx-auto"/> -->
            </div>
          </div>
        </div>
      <div class="pt-10 pb-14 bg-primary-700" style="background: hsl(209 64% 22%)">
        <h2 class="text-4xl text-white font-medium mb-10 text-center font-assistant">
          <span class="border-b-2 border-civ-red px-4" >Recent Work</span>
        </h2>
        <PageCarousel fadeColor="#14395c" class="mx-auto" />
      </div>

      <div class="w-full px-4 py-16 relative min-h-[44rem] flex">
        <div class="max-w-7xl mx-auto flex">
          <div class="w-full flex flex-col md:flex-row items-center justify-around">
            <div class="w-full md:w-1/2">
              <p class="text-4xl text-primary-700 font-assistant">
                We build public understanding of AI capabilities and dangers.
              </p>
              <p class="text-xl text-primary-700 font-assistant mt-4">
                Society will soon have to make tough decisions about how to handle AI. At CivAI, we believe that direct experience with AI is crucial for making those decisions well.
              </p>
            </div>
            <div class="w-full max-w-96 text-right">
              <!-- Some image or something -->
              <img src="/assets/side-image.png" class="w-[40rem]" />
            </div>
          </div>
        </div>
      </div>

      </div>
    {/if}

    <div class="w-full px-4 py-12 relative bg-civ-red font-assistant">
      <div class="max-w-5xl mx-auto flex flex-col md:flex-row items-center justify-center">
        <div class="md:w-1/2 text-center mb-6 md:mb-0 md:pr-8">
          <h2 class="text-4xl text-white font-assistant mb-2">Subscribe to our Newsletter</h2>
          <p class="text-white max-w-sm mx-auto text-base">We'll also notify you of future projects from CivAI.</p>
        </div>
        <div class="md:w-1/2 w-full max-w-md"> 
          <NewsletterForm />
        </div>
      </div>
    </div>

  </div>

  {#if !getFlag('oldLayout')}
    <FeaturedPagesFooter />
  {/if}
</div>

<style>
  .city-background {
    opacity: 0.85;
    animation: slide 600s linear infinite;
    background-size: auto 100%;
  }

  .city-foreground {
    opacity: 0.85;
    background-size: auto 100%;
  }

  @keyframes slide {
    0% {
      transform: translateX(-50%);
    }
    100% {
      transform: translateX(0);
    }
  }
</style>

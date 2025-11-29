import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

// Book configuration
const bookTitle = 'The AI Matrix';
const bookSubtitle = 'When Artificial Intelligence Becomes Reality';
const authorName = 'AI Matrix Project';
const bookDescription = 'Explore the intersection of artificial intelligence and reality, where the lines between human and machine intelligence blur in our increasingly AI-driven world.';

const config: Config = {
  title: bookTitle,
  tagline: bookSubtitle,
  favicon: 'img/favicon.ico',

  // Set the production url of your site here
  url: 'https://ai-matrix-book.github.io',
  // Set the /<baseUrl>/ pathname under which your site is served
  baseUrl: '/AI_MATRIX_BOOK/',

  // GitHub pages deployment config
  organizationName: 'ai-matrix-book',
  projectName: 'AI_MATRIX_BOOK',

  onBrokenLinks: 'throw',
  onBrokenMarkdownLinks: 'warn',

  // Even if you don't use internationalization, you can use this field to set
  // useful metadata like html lang
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
          editUrl: 'https://github.com/ai-matrix-book/AI_MATRIX_BOOK/tree/main/',
        },
        blog: false, // Disable blog for book focus
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  themeConfig: {
    // Book metadata
    metadata: [
      {name: 'keywords', content: 'artificial intelligence, AI matrix, machine learning, technology philosophy, digital consciousness'},
      {name: 'description', content: bookDescription},
      {name: 'author', content: authorName},
    ],
    
    // Social card
    image: 'img/ai-matrix-social-card.jpg',
    
    navbar: {
      title: bookTitle,
      logo: {
        alt: 'AI Matrix Logo',
        src: 'img/logo.svg',
      },
      items: [
        {
          type: 'docSidebar',
          sidebarId: 'bookSidebar',
          position: 'left',
          label: '📖 Read the Book',
        },
        {
          href: 'https://github.com/ai-matrix-book/AI_MATRIX_BOOK',
          label: 'GitHub',
          position: 'right',
        },
      ],
    },
    
    footer: {
      style: 'dark',
      links: [
        {
          title: 'The AI Matrix',
          items: [
            {
              label: 'Table of Contents',
              to: '/docs/table-of-contents',
            },
            {
              label: 'Introduction',
              to: '/docs/introduction',
            },
          ],
        },
        {
          title: 'Parts',
          items: [
            {
              label: 'Part I: The Matrix Emerges',
              to: '/docs/chapter-1',
            },
            {
              label: 'Part II: Living in the Matrix',
              to: '/docs/chapter-3',
            },
            {
              label: 'Part III: Controlling the Matrix',
              to: '/docs/chapter-5',
            },
          ],
        },
        {
          title: 'More',
          items: [
            {
              label: 'Bibliography',
              to: '/docs/bibliography',
            },
            {
              label: 'GitHub',
              href: 'https://github.com/ai-matrix-book/AI_MATRIX_BOOK',
            },
          ],
        },
      ],
      copyright: `Copyright © ${new Date().getFullYear()} ${bookTitle}. Built with Docusaurus and Reusable Intelligence.`,
    },
    
    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
      additionalLanguages: ['python', 'javascript', 'typescript'],
    },
    
    // Enhanced theme config for AI Matrix
    colorMode: {
      defaultMode: 'dark',
      disableSwitch: false,
      respectPrefersColorScheme: true,
    },
    
    // AI Matrix specific styling
    announcementBar: {
      id: 'ai_matrix_launch',
      content: '🤖 Welcome to The AI Matrix - Explore where artificial intelligence becomes reality',
      backgroundColor: '#000',
      textColor: '#00ff00',
      isCloseable: true,
    },
    
  } satisfies Preset.ThemeConfig,

  // Custom styling
  stylesheets: [
    {
      href: 'https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Source+Code+Pro:wght@300;400;600&display=swap',
      type: 'text/css',
    },
  ],

  plugins: [],
};

export default config;
import {SidebarsConfig} from '@docusaurus/plugin-content-docs';

/**
 * "The AI Matrix" Book Structure
 * Reusable Intelligence Architecture Applied
 */
const sidebars: SidebarsConfig = {
  bookSidebar: [
    // Front Matter
    {
      type: 'category',
      label: '🤖 Book Information',
      items: [
        'table-of-contents',
        'introduction',
      ],
    },
    
    // Part I: The Matrix Emerges
    {
      type: 'category', 
      label: '🌐 Part I: The Matrix Emerges',
      items: [
        'chapter-1',
        'chapter-2',
      ],
    },
    
    // Part II: Living in the Matrix
    {
      type: 'category',
      label: '🧠 Part II: Living in the Matrix', 
      items: [
        'chapter-3',
        'chapter-4',
      ],
    },
    
    // Part III: Controlling the Matrix
    {
      type: 'category',
      label: '⚡ Part III: Controlling the Matrix',
      items: [
        'chapter-5', 
        'chapter-6',
      ],
    },
    
    // Back Matter
    {
      type: 'category',
      label: '📚 References & Information',
      items: [
        'conclusion',
        'bibliography',
        'acknowledgments',
        'about-author',
      ],
    },
  ],
};

export default sidebars;
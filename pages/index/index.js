const postStore = require('../../utils/postStore')

Page({
  data: {
    active: 'all',
    tabs: [
      { key: 'all', name: '全部' },
      { key: 'job', name: '招聘' },
      { key: 'secondhand', name: '二手' },
      { key: 'rent', name: '租房' },
      { key: 'service', name: '服务' }
    ],
    categoryMap: {
      job: '招聘',
      secondhand: '二手',
      rent: '租房',
      service: '本地服务'
    },
    posts: []
  },

  onShow() {
    this.refresh()
  },

  onSwitch(e) {
    this.setData({ active: e.currentTarget.dataset.key })
    this.refresh()
  },

  refresh() {
    const posts = postStore.listByCategory(this.data.active)
    this.setData({ posts })
  }
})

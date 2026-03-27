const postStore = require('../../utils/postStore')

Page({
  data: {
    posts: [],
    categoryMap: {
      job: '招聘',
      secondhand: '二手',
      rent: '租房',
      service: '本地服务'
    }
  },
  onLoad(query) {
    const category = query.category || 'all'
    this.setData({ posts: postStore.listByCategory(category) })
  }
})

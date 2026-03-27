const postStore = require('../../utils/postStore')

Page({
  data: {
    categories: [
      { key: 'job', name: '招聘' },
      { key: 'secondhand', name: '二手' },
      { key: 'rent', name: '租房' },
      { key: 'service', name: '本地服务' }
    ],
    categoryNames: ['招聘', '二手', '租房', '本地服务'],
    categoryIndex: 0,
    title: '',
    desc: '',
    price: '',
    contact: ''
  },

  onCategoryChange(e) {
    this.setData({ categoryIndex: Number(e.detail.value) })
  },

  onTitle(e) { this.setData({ title: e.detail.value }) },
  onDesc(e) { this.setData({ desc: e.detail.value }) },
  onPrice(e) { this.setData({ price: e.detail.value }) },
  onContact(e) { this.setData({ contact: e.detail.value }) },

  submit() {
    const { categories, categoryIndex, title, desc, price, contact } = this.data

    if (!title.trim() || !desc.trim() || !contact.trim()) {
      wx.showToast({ title: '请填写标题、描述、联系方式', icon: 'none' })
      return
    }

    postStore.add({
      category: categories[categoryIndex].key,
      title: title.trim(),
      desc: desc.trim(),
      price: price.trim(),
      contact: contact.trim()
    })

    wx.showToast({ title: '发布成功', icon: 'success' })
    this.setData({ title: '', desc: '', price: '', contact: '' })
    setTimeout(() => wx.switchTab({ url: '/pages/index/index' }), 350)
  }
})

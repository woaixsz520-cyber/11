const STORAGE_KEY = 'tc_posts'

function read() {
  return wx.getStorageSync(STORAGE_KEY) || []
}

function save(posts) {
  wx.setStorageSync(STORAGE_KEY, posts)
}

function add(post) {
  const list = read()
  list.unshift({
    id: `${Date.now()}`,
    createdAt: new Date().toISOString(),
    ...post
  })
  save(list)
  return list[0]
}

function listByCategory(category = 'all') {
  const list = read()
  if (category === 'all') return list
  return list.filter((item) => item.category === category)
}

module.exports = {
  add,
  listByCategory
}

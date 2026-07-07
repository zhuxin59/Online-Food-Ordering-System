<template>
  <div class="app-container">
    <!-- 顶部导航 -->
    <el-header v-if="isLoggedIn" class="header">
      <div class="header-content">
        <h2>网上售饭系统</h2>
        <div class="user-info">
          <template v-if="!isAdmin">
            <div class="user-avatar" @click="goToProfile">
              <el-avatar :size="36" :src="currentUser.avatar || defaultAvatar">
                {{ currentUser.name ? currentUser.name.charAt(0) : '用户' }}
              </el-avatar>
            </div>
          </template>
          <span class="user-name">{{ isAdmin ? '管理员' : currentUser.name }}</span>
          <el-button type="danger" size="small" round @click="logout">退出</el-button>
        </div>
      </div>
      <el-menu mode="horizontal" :default-active="activeMenu" @select="handleMenuSelect">
        <el-menu-item index="home">首页</el-menu-item>
        <template v-if="isAdmin">
          <el-menu-item index="admin">学生管理</el-menu-item>
          <el-menu-item index="meals-admin">餐种管理</el-menu-item>
          <el-menu-item index="recharge-admin">
            <span>充值审核</span>
            <span v-if="pendingRecharges.length > 0" class="nav-badge">
              {{ pendingRecharges.length > 99 ? '99+' : pendingRecharges.length }}
            </span>
          </el-menu-item>
          <el-menu-item index="ratings-admin">评价管理</el-menu-item>
          <el-menu-item index="stats">统计查询</el-menu-item>
        </template>
        <template v-else>
          <el-menu-item index="meals">餐种浏览</el-menu-item>
          <el-menu-item index="orders">我的订单</el-menu-item>
          <el-menu-item index="profile">个人信息</el-menu-item>
        </template>
      </el-menu>
    </el-header>

    <!-- 登录/注册页面 -->
    <div v-if="!isLoggedIn" class="login-container">
      <el-card class="login-card">
        <h2>网上售饭系统</h2>
        <el-tabs v-model="loginTab">
          <el-tab-pane label="学生登录" name="student-login">
            <el-form @submit.prevent="handleLogin">
              <el-form-item label="学号">
                <el-input v-model="loginForm.student_id" placeholder="请输入学号" />
              </el-form-item>
              <el-form-item label="密码">
                <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" />
              </el-form-item>
              <el-button type="primary" native-type="submit" style="width: 100%">登录</el-button>
            </el-form>
            <div class="switch-link">
              <el-link type="primary" @click="loginTab = 'register'">没有账号？去注册</el-link>
            </div>
          </el-tab-pane>
          <el-tab-pane label="注册" name="register">
            <el-form @submit.prevent="handleRegister">
              <el-form-item label="学号">
                <el-input v-model="registerForm.student_id" placeholder="请输入学号" />
              </el-form-item>
              <el-form-item label="姓名">
                <el-input v-model="registerForm.name" placeholder="请输入姓名" />
              </el-form-item>
              <el-form-item label="密码">
                <el-input v-model="registerForm.password" type="password" placeholder="请输入密码" />
              </el-form-item>
              <el-form-item label="手机号">
                <el-input v-model="registerForm.phone" placeholder="请输入手机号（可选）" />
              </el-form-item>
              <el-button type="primary" native-type="submit" style="width: 100%">注册</el-button>
            </el-form>
            <div class="switch-link">
              <el-link type="primary" @click="loginTab = 'student-login'">已有账号？去登录</el-link>
            </div>
          </el-tab-pane>
          <el-tab-pane label="管理员登录" name="admin-login">
            <el-form @submit.prevent="handleAdminLogin">
              <el-form-item label="用户名">
                <el-input v-model="loginForm.username" placeholder="请输入用户名" />
              </el-form-item>
              <el-form-item label="密码">
                <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" />
              </el-form-item>
              <el-button type="primary" native-type="submit" style="width: 100%">登录</el-button>
            </el-form>
            <div class="switch-link">
              <el-text type="info">默认账号：admin / admin123</el-text>
            </div>
          </el-tab-pane>
        </el-tabs>
      </el-card>
    </div>

    <!-- 主内容区 -->
    <div v-else class="main-content">
      <!-- 首页 -->
      <div v-show="activeMenu === 'home'" class="page">
        <template v-if="isAdmin">
          <h2>欢迎使用网上售饭系统 - 管理员</h2>
          <el-row :gutter="20">
            <el-col :span="8">
              <el-card>
                <template #header>学生总数</template>
                <div class="stat-value">{{ students.length }}</div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card>
                <template #header>餐种总数</template>
                <div class="stat-value">{{ allMeals.length }}</div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card>
                <template #header>待处理充值申请</template>
                <div class="stat-value" style="color: #f56c6c">{{ pendingRecharges.length }}</div>
              </el-card>
            </el-col>
          </el-row>
          <el-card style="margin-top: 20px">
            <template #header>快捷操作</template>
            <el-button type="primary" @click="activeMenu = 'admin'">学生管理</el-button>
            <el-button type="success" @click="activeMenu = 'meals-admin'">餐种管理</el-button>
            <el-button type="warning" @click="activeMenu = 'recharge-admin'">充值审核</el-button>
            <el-button type="info" @click="activeMenu = 'stats'">统计查询</el-button>
          </el-card>
        </template>
        <template v-else>
          <h2>欢迎使用网上售饭系统</h2>
          <el-row :gutter="20">
            <el-col :span="8">
              <el-card>
                <template #header>我的余额</template>
                <div class="stat-value">¥{{ profile.balance || 0 }}</div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card>
                <template #header>总订单数</template>
                <div class="stat-value">{{ orderCount }}</div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card>
                <template #header>账户状态</template>
                <div class="stat-value">
                  <el-tag :type="profile.status === 'active' ? 'success' : 'warning'">
                    {{ profile.status === 'active' ? '正常' : '待审核' }}
                  </el-tag>
                </div>
              </el-card>
            </el-col>
          </el-row>
          <el-card style="margin-top: 20px">
            <template #header>快捷操作</template>
            <el-button type="primary" @click="activeMenu = 'meals'">浏览餐种</el-button>
            <el-button type="success" @click="activeMenu = 'orders'">查看订单</el-button>
            <el-button type="warning" @click="activeMenu = 'recharge'">余额充值</el-button>
          </el-card>
        </template>
      </div>

      <!-- 餐种浏览 -->
      <div v-show="activeMenu === 'meals'" class="page">
        <h2>餐种浏览</h2>
        <el-tabs v-model="mealGroup" @tab-change="loadMeals">
          <el-tab-pane label="全部" name="" />
          <el-tab-pane v-for="group in mealGroups" :key="group" :label="group" :name="group" />
        </el-tabs>

        <el-row :gutter="20">
          <el-col v-for="meal in meals" :key="meal.id" :span="6">
            <el-card class="meal-card">
              <div class="meal-image" v-if="meal.image">
                <img :src="meal.image" style="width: 100%; height: 100%; object-fit: cover; border-radius: 50%;" />
              </div>
              <div class="meal-image" v-else>{{ meal.name.charAt(0) }}</div>
              <div class="meal-name">{{ meal.name }}</div>
              <div class="meal-group">{{ meal.group_name }}</div>
              <div class="meal-price">¥{{ meal.price }}</div>
              <div class="meal-stock">库存: {{ meal.stock }}</div>
              <div class="meal-rating">
                <el-rate v-model="meal.rating" disabled show-score />
              </div>
              <div class="meal-actions">
                <el-input-number v-model="cartItems[meal.id]" :min="0" :max="meal.stock" size="small" />
                <el-button type="primary" size="small" @click="addToCart(meal)">加入购物车</el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-card v-if="cartCount > 0" class="cart-panel">
          <template #header>
            <span>购物车 ({{ cartCount }}件商品)</span>
            <el-button type="danger" size="small" @click="clearCart">清空</el-button>
          </template>
          <div v-for="(qty, mealId) in cartItems" :key="mealId">
            <div v-if="qty > 0" class="cart-item">
              <span>{{ getMealName(mealId) }}</span>
              <span>x {{ qty }}</span>
              <span>¥{{ getMealPrice(mealId) * qty }}</span>
              <el-button type="danger" size="small" @click="cartItems[mealId] = 0">删除</el-button>
            </div>
          </div>
          <div class="cart-total">总计: ¥{{ cartTotal }}</div>
          <el-button type="success" style="width: 100%; margin-top: 10px" @click="submitOrder">提交订单</el-button>
        </el-card>
      </div>

      <!-- 我的订单 -->
      <div v-show="activeMenu === 'orders'" class="page">
        <h2>我的订单</h2>
        <el-table :data="orders" border>
          <el-table-column prop="created_at" label="下单时间" width="180" />
          <el-table-column prop="meal_name" label="菜品名称" />
          <el-table-column prop="group_name" label="分类" width="100" />
          <el-table-column prop="quantity" label="数量" width="80" />
          <el-table-column prop="total_price" label="金额" width="100">
            <template #default="{ row }">¥{{ row.total_price }}</template>
          </el-table-column>
          <el-table-column label="操作" width="150">
            <template #default="{ row }">
              <el-button size="small" @click="showRatingDialog(row)">评价</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 学生充值申请 -->
      <div v-show="activeMenu === 'recharge'" class="page">
        <h2>余额充值</h2>
        <el-card style="max-width: 500px">
          <el-form :model="rechargeApplyForm" label-width="100px">
            <el-form-item label="当前余额">
              <span style="font-size: 18px; font-weight: bold; color: #667eea;">¥{{ profile.balance || 0 }}</span>
            </el-form-item>
            <el-form-item label="充值金额">
              <el-input-number v-model="rechargeApplyForm.amount" :min="1" :step="10" controls-position="right"
                style="width: 100%" />
            </el-form-item>
            <el-form-item label="充值方式">
              <el-select v-model="rechargeApplyForm.method">
                <el-option label="微信支付" value="wechat" />
                <el-option label="支付宝" value="alipay" />
                <el-option label="现金" value="cash" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" style="width: 100%" @click="submitRechargeApply">提交充值申请</el-button>
            </el-form-item>
          </el-form>
        </el-card>
        <el-card style="max-width: 500px; margin-top: 20px">
          <template #header>充值记录</template>
          <el-table :data="rechargeHistory" border>
            <el-table-column prop="amount" label="金额">
              <template #default="{ row }">¥{{ row.amount }}</template>
            </el-table-column>
            <el-table-column prop="method" label="方式">
              <template #default="{ row }">
                {{ row.method === 'wechat' ? '微信支付' : row.method === 'alipay' ? '支付宝' : '现金' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态">
              <template #default="{ row }">
                <el-tag :type="row.status === 'approved' ? 'success' : row.status === 'pending' ? 'warning' : 'danger'">
                  {{ row.status === 'approved' ? '已通过' : row.status === 'pending' ? '待审核' : '已拒绝' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="申请时间" />
            <el-table-column prop="approved_at" label="处理时间" />
          </el-table>
        </el-card>
      </div>

      <!-- 管理员充值审核 -->
      <div v-show="activeMenu === 'recharge-admin'" class="page">
        <h2>充值审核</h2>
        <el-button type="primary" @click="loadRechargeApplications">刷新</el-button>
        <el-table :data="pendingRecharges" border style="margin-top: 20px">
          <el-table-column prop="student_id" label="学号" />
          <el-table-column prop="student_name" label="姓名" />
          <el-table-column prop="amount" label="金额">
            <template #default="{ row }">¥{{ row.amount }}</template>
          </el-table-column>
          <el-table-column prop="method" label="方式">
            <template #default="{ row }">
              {{ row.method === 'wechat' ? '微信支付' : row.method === 'alipay' ? '支付宝' : '现金' }}
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="申请时间" />
          <el-table-column label="操作" width="220">
            <template #default="{ row }">
              <el-button type="success" size="small" @click="approveRecharge(row.id)">通过</el-button>
              <el-button type="warning" size="small" @click="rejectRecharge(row.id)">拒绝</el-button>
              <el-button type="danger" size="small" @click="deleteRecharge(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 评价管理 -->
      <div v-show="activeMenu === 'ratings-admin'" class="page">
        <h2>评价管理</h2>
        <el-button type="primary" @click="loadAllRatings">刷新</el-button>
        <el-table :data="allRatings" border style="margin-top: 20px">
          <el-table-column prop="student_name" label="学生姓名" />
          <el-table-column prop="meal_name" label="菜品名称" />
          <el-table-column prop="rating" label="评分">
            <template #default="{ row }">
              <el-rate v-model="row.rating" disabled size="small" />
            </template>
          </el-table-column>
          <el-table-column prop="comment" label="评价内容" />
          <el-table-column prop="created_at" label="评价时间" />
        </el-table>
      </div>

      <!-- 个人信息 -->
      <div v-show="activeMenu === 'profile'" class="page">
        <h2>个人信息</h2>
        <el-card>
          <div class="profile-header">
            <div class="avatar-section">
              <el-avatar :size="80" :src="currentUser.avatar || defaultAvatar">
                {{ currentUser.name ? currentUser.name.charAt(0) : '用户' }}
              </el-avatar>
              <el-upload class="avatar-uploader" :show-file-list="false" :http-request="handleAvatarUpload">
                <el-button type="primary" size="small" round>更换头像</el-button>
              </el-upload>
            </div>
          </div>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="学号">{{ profile.student_id }}</el-descriptions-item>
            <el-descriptions-item label="姓名">{{ profile.name }}</el-descriptions-item>
            <el-descriptions-item label="手机号">
              <div style="display: flex; align-items: center; gap: 8px;">
                <template v-if="!editingPhone">
                  <span>{{ profile.phone || '未填写' }}</span>
                  <el-button link type="primary" size="small" @click="startEditPhone">
                    {{ profile.phone ? '修改' : '补录' }}
                  </el-button>
                </template>
                <template v-else>
                  <el-input v-model="editPhoneForm.phone" size="small" style="width: 180px" placeholder="请输入手机号" />
                  <el-button type="primary" size="small" @click="savePhone">保存</el-button>
                  <el-button link type="info" size="small" @click="editingPhone = false">取消</el-button>
                </template>
              </div>
            </el-descriptions-item>
            <el-descriptions-item label="账户状态">
              <el-tag :type="profile.status === 'active' ? 'success' : 'warning'">
                {{ profile.status === 'active' ? '正常' : '待审核' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="余额">¥{{ profile.balance || 0 }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </div>

      <!-- 统计查询（管理员） -->
      <div v-show="activeMenu === 'stats'" class="page">
        <h2>统计查询</h2>
        <el-tabs>
          <el-tab-pane label="日统计">
            <el-date-picker v-model="statsDate" type="date" placeholder="选择日期" @change="loadDailyStats" />
            <el-button @click="loadDailyStats" type="primary">查询</el-button>
            <el-card style="margin-top: 20px">
              <el-row :gutter="20">
                <el-col :span="6">
                  <div class="stat-box">收入: ¥{{ dailyStats.income }}</div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-box">订单数: {{ dailyStats.order_count }}</div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-box">充值: ¥{{ dailyStats.recharge }}</div>
                </el-col>
              </el-row>
              <el-table :data="dailyStats.sales" border style="margin-top: 20px">
                <el-table-column prop="name" label="菜品" />
                <el-table-column prop="group_name" label="分类" />
                <el-table-column prop="total_quantity" label="销量" />
                <el-table-column prop="total_amount" label="销售额" />
              </el-table>
            </el-card>
          </el-tab-pane>
          <el-tab-pane label="月统计">
            <el-date-picker v-model="statsMonth" type="month" placeholder="选择月份" @change="loadMonthlyStats" />
            <el-button @click="loadMonthlyStats" type="primary">查询</el-button>
            <el-card style="margin-top: 20px">
              <el-row :gutter="20">
                <el-col :span="6">
                  <div class="stat-box">月收入: ¥{{ monthlyStats.income }}</div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-box">订单数: {{ monthlyStats.order_count }}</div>
                </el-col>
              </el-row>
              <el-table :data="monthlyStats.sales" border style="margin-top: 20px">
                <el-table-column prop="name" label="菜品" />
                <el-table-column prop="group_name" label="分类" />
                <el-table-column prop="total_quantity" label="销量" />
                <el-table-column prop="total_amount" label="销售额" />
              </el-table>
            </el-card>
          </el-tab-pane>
          <el-tab-pane label="菜品统计">
            <el-button @click="loadMealStats" type="primary">刷新</el-button>
            <el-table :data="mealStats" border style="margin-top: 20px">
              <el-table-column prop="name" label="菜品" />
              <el-table-column prop="group_name" label="分类" />
              <el-table-column prop="price" label="单价" />
              <el-table-column prop="stock" label="库存" />
              <el-table-column prop="rating" label="评分" />
              <el-table-column prop="sold_count" label="总销量" />
              <el-table-column prop="total_amount" label="总销售额" />
            </el-table>
          </el-tab-pane>
        </el-tabs>
      </div>

      <!-- 学生管理（管理员） -->
      <div v-show="activeMenu === 'admin'" class="page">
        <h2>学生管理</h2>
        <el-button @click="loadStudents" type="primary">刷新</el-button>
        <el-table :data="students" border style="margin-top: 20px">
          <el-table-column prop="student_id" label="学号" />
          <el-table-column prop="name" label="姓名" />
          <el-table-column prop="phone" label="手机号" />
          <el-table-column prop="balance" label="余额" />
          <el-table-column prop="status" label="状态">
            <template #default="{ row }">
              <el-tag :type="row.status === 'active' ? 'success' : row.status === 'pending' ? 'warning' : 'danger'">
                {{ row.status === 'active' ? '正常' : row.status === 'pending' ? '待审核' : '已拒绝' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="注册时间" />
          <el-table-column label="操作" width="280">
            <template #default="{ row }">
              <el-button v-if="row.status === 'pending'" type="success" size="small"
                @click="handleApprove(row.id)">通过</el-button>
              <el-button v-if="row.status === 'pending'" type="danger" size="small"
                @click="handleReject(row.id)">拒绝</el-button>
              <el-button type="primary" size="small" @click="showRechargeDialog(row)">充值</el-button>
              <el-button type="danger" size="small" @click="confirmDeleteStudent(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 餐种管理（管理员） -->
      <div v-show="activeMenu === 'meals-admin'" class="page">
        <h2>餐种管理</h2>
        <el-button type="primary" @click="showMealDialog()">添加餐种</el-button>
        <el-table :data="allMeals" border style="margin-top: 20px">
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="name" label="名称" />
          <el-table-column prop="group_name" label="分类" />
          <el-table-column prop="price" label="单价" />
          <el-table-column prop="stock" label="库存" />
          <el-table-column prop="rating" label="评分" />
          <el-table-column prop="available" label="状态">
            <template #default="{ row }">
              <el-tag :type="row.available ? 'success' : 'danger'">{{ row.available ? '上架' : '下架' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作">
            <template #default="{ row }">
              <el-button size="small" @click="showMealDialog(row)">编辑</el-button>
              <el-button type="danger" size="small" @click="handleDeleteMeal(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 餐种编辑对话框 -->
        <el-dialog v-model="mealDialogVisible" :title="editingMeal?.id ? '编辑餐种' : '添加餐种'">
          <el-form :model="mealForm" label-width="80px">
            <el-form-item label="名称"><el-input v-model="mealForm.name" /></el-form-item>
            <el-form-item label="分类">
              <el-select v-model="mealForm.group_name">
                <el-option v-for="g in mealGroups" :key="g" :label="g" :value="g" />
              </el-select>
            </el-form-item>
            <el-form-item label="价格"><el-input-number v-model="mealForm.price" :min="0" /></el-form-item>
            <el-form-item label="库存"><el-input-number v-model="mealForm.stock" :min="0" /></el-form-item>
            <el-form-item label="图片">
              <div v-if="mealForm.image" style="margin-bottom: 10px;">
                <img :src="mealForm.image"
                  style="width: 120px; height: 120px; object-fit: cover; border-radius: 8px;" />
              </div>
              <el-upload class="avatar-uploader" :show-file-list="false" :http-request="handleMealImageUpload">
                <el-button type="primary" size="small">上传图片</el-button>
              </el-upload>
            </el-form-item>
            <el-form-item label="描述"><el-input v-model="mealForm.description" type="textarea" /></el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="mealDialogVisible = false">取消</el-button>
            <el-button type="primary" @click="saveMeal">保存</el-button>
          </template>
        </el-dialog>
      </div>
    </div>

    <!-- 评价对话框 -->
    <el-dialog v-model="ratingDialogVisible" title="评价菜品">
      <el-form :model="ratingForm">
        <el-form-item label="评分">
          <el-rate v-model="ratingForm.rating" allow-half />
        </el-form-item>
        <el-form-item label="评价">
          <el-input v-model="ratingForm.comment" type="textarea" placeholder="请输入评价内容" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="ratingDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRating">提交</el-button>
      </template>
    </el-dialog>

    <!-- 充值对话框 -->
    <el-dialog v-model="rechargeDialogVisible" title="充值">
      <el-form :model="rechargeForm">
        <el-form-item label="学号">{{ rechargeForm.student_id }}</el-form-item>
        <el-form-item label="姓名">{{ rechargeForm.name }}</el-form-item>
        <el-form-item label="充值金额">
          <el-input-number v-model="rechargeForm.amount" :min="1" :step="10" controls-position="right"
            style="width: 200px" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rechargeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRecharge">确认充值</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from './api.js'

// 状态
const isLoggedIn = ref(false)
const isAdmin = ref(false)
const currentUser = ref({})
const activeMenu = ref('home')
const loginTab = ref('student-login')

// 登录/注册表单
const loginForm = ref({ student_id: '', password: '', username: '' })
const registerForm = ref({ student_id: '', name: '', password: '', phone: '' })

// 学生信息
const profile = ref({})
const orders = ref([])
const orderCount = computed(() => orders.value.length)
const editingPhone = ref(false)
const editPhoneForm = ref({ phone: '' })
const defaultAvatar = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMDAgMTAwIj48Y2lyY2xlIGN4PSI1MCIgY3k9IjUwIiByPSI0NSIgZmlsbD0iIzY2N2V5YSIvPjxjaXJjbGUgY3g9IjUwIiBjeT0iNTAiIHI9IjI1IiBmaWxsPSIjZmZmZiIvPjwvc3ZnPg=='

const goToProfile = () => {
  activeMenu.value = 'profile'
  sessionStorage.setItem('canteen_active_menu', 'profile')
}

// 餐种
const meals = ref([])
const allMeals = ref([])
const mealGroups = ref([])
const mealGroup = ref('')
const cartItems = ref({})
const cartCount = computed(() => Object.values(cartItems.value).reduce((a, b) => a + b, 0))
const cartTotal = computed(() => {
  let total = 0
  for (const [mealId, qty] of Object.entries(cartItems.value)) {
    if (qty > 0) {
      const meal = meals.value.find(m => m.id === parseInt(mealId))
      if (meal) total += meal.price * qty
    }
  }
  return total.toFixed(2)
})

// 管理员
const students = ref([])
const dailyStats = ref({ income: 0, order_count: 0, recharge: 0, sales: [] })
const monthlyStats = ref({ income: 0, order_count: 0, sales: [] })
const mealStats = ref([])
const statsDate = ref(new Date())
const statsMonth = ref(new Date())

// 对话框
const ratingDialogVisible = ref(false)
const ratingForm = ref({ order_id: null, meal_id: null, rating: 5, comment: '' })
const rechargeDialogVisible = ref(false)
const rechargeForm = ref({ student_id: '', name: '', amount: 100 })
const mealDialogVisible = ref(false)
const editingMeal = ref(null)
const mealForm = ref({ name: '', group_name: '', price: 0, stock: 100, description: '' })

// 充值申请
const rechargeApplyForm = ref({ amount: 100, method: 'wechat' })
const rechargeHistory = ref([])
const pendingRecharges = ref([])
const allRatings = ref([])
let rechargeRefreshTimer = null
let ratingsRefreshTimer = null

// 方法
const handleLogin = async () => {
  try {
    const res = await api.login({ ...loginForm.value, user_type: 'student' })
    if (res.success) {
      currentUser.value = res.user
      isAdmin.value = false
      isLoggedIn.value = true
      sessionStorage.setItem('canteen_user', JSON.stringify(res.user))
      loadProfile()
      loadOrders()
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('登录失败')
  }
}

const handleAdminLogin = async () => {
  try {
    const res = await api.login({ username: loginForm.value.username, password: loginForm.value.password, user_type: 'admin' })
    if (res.success) {
      currentUser.value = res.user
      isAdmin.value = true
      isLoggedIn.value = true
      sessionStorage.setItem('canteen_admin', JSON.stringify(res.user))
      loadStudents()
      loadAllMeals()
      loadMealStats()
      loadRechargeApplications()
      startRechargeRefresh()
      startRatingsRefresh()
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('登录失败')
  }
}

const handleRegister = async () => {
  try {
    const res = await api.register(registerForm.value)
    if (res.success) {
      ElMessage.success('注册成功，请等待管理员审核')
      loginTab.value = 'student-login'
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('注册失败')
  }
}

const logout = () => {
  stopRechargeRefresh()
  stopRatingsRefresh()
  isLoggedIn.value = false
  isAdmin.value = false
  currentUser.value = {}
  activeMenu.value = 'home'
  sessionStorage.removeItem('canteen_user')
  sessionStorage.removeItem('canteen_admin')
  sessionStorage.removeItem('canteen_active_menu')
  loginForm.value = { student_id: '', password: '', username: '' }
  registerForm.value = { student_id: '', name: '', password: '', phone: '' }
}

const savePhone = async () => {
  if (!editPhoneForm.value.phone) {
    ElMessage.warning('请输入手机号')
    return
  }
  try {
    const res = await api.updateProfile({ student_id: currentUser.value.student_id, phone: editPhoneForm.value.phone })
    if (res.success) {
      ElMessage.success('手机号更新成功')
      editingPhone.value = false
      profile.value.phone = editPhoneForm.value.phone
      currentUser.value.phone = editPhoneForm.value.phone
      sessionStorage.setItem('canteen_user', JSON.stringify(currentUser.value))
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('更新失败')
  }
}

const startEditPhone = () => {
  editPhoneForm.value.phone = profile.value.phone || ''
  editingPhone.value = true
}

const handleAvatarUpload = async (options) => {
  const { file, onSuccess, onError } = options
  try {
    const res = await api.uploadImage(file)
    if (res.success) {
      const avatarUrl = res.url
      currentUser.value.avatar = avatarUrl
      sessionStorage.setItem('canteen_user', JSON.stringify(currentUser.value))
      await api.updateProfile({ student_id: currentUser.value.student_id, avatar: avatarUrl })
      ElMessage.success('头像更新成功')
      if (onSuccess) onSuccess(res)
    } else {
      ElMessage.error(res.message)
      if (onError) onError(res.message)
    }
  } catch (e) {
    ElMessage.error('头像上传失败')
    if (onError) onError(e.message)
  }
}

const loadProfile = async () => {
  if (!currentUser.value.student_id) return
  const res = await api.getProfile(currentUser.value.student_id)
  if (res.success) profile.value = res.student
}

const loadOrders = async () => {
  if (!currentUser.value.student_id) return
  const res = await api.getOrderHistory(currentUser.value.student_id)
  if (res.success) orders.value = res.orders
}

const loadMealGroups = async () => {
  const res = await api.getMealGroups()
  if (res.success) mealGroups.value = res.groups
}

const loadMeals = async () => {
  const res = await api.getMeals(mealGroup.value)
  if (res.success) {
    meals.value = res.meals
    // 初始化购物车
    res.meals.forEach(m => {
      if (!cartItems.value[m.id]) cartItems.value[m.id] = 0
    })
  }
}

const loadStudents = async () => {
  const res = await api.getStudents()
  if (res.success) students.value = res.students
}

const loadAllMeals = async () => {
  const res = await api.getMeals()
  if (res.success) allMeals.value = res.meals
}

const loadDailyStats = async () => {
  const date = statsDate.value.toISOString().split('T')[0]
  const res = await api.getDailyStats(date)
  if (res.success) dailyStats.value = res
}

const loadMonthlyStats = async () => {
  const d = statsMonth.value
  const year = d.getFullYear()
  const month = d.getMonth() + 1
  const res = await api.getMonthlyStats(year, month)
  if (res.success) monthlyStats.value = res
}

const loadMealStats = async () => {
  const res = await api.getMealStats()
  if (res.success) mealStats.value = res.meals
}

const handleMenuSelect = (key) => {
  activeMenu.value = key
  sessionStorage.setItem('canteen_active_menu', key)
  if (key === 'meals') loadMeals()
  if (key === 'stats') {
    loadDailyStats()
    loadMonthlyStats()
    loadMealStats()
  }
}

const addToCart = (meal) => {
  if (cartItems.value[meal.id] > 0) {
    ElMessage.success(`已添加 ${meal.name} 到购物车`)
  }
}

const clearCart = () => {
  cartItems.value = {}
  ElMessage.info('购物车已清空')
}

const getMealName = (mealId) => {
  const meal = meals.value.find(m => m.id === parseInt(mealId))
  return meal ? meal.name : ''
}

const getMealPrice = (mealId) => {
  const meal = meals.value.find(m => m.id === parseInt(mealId))
  return meal ? meal.price : 0
}

const submitOrder = async () => {
  const items = Object.entries(cartItems.value)
    .filter(([_, qty]) => qty > 0)
    .map(([mealId, quantity]) => ({ meal_id: parseInt(mealId), quantity }))

  if (items.length === 0) {
    ElMessage.warning('购物车为空')
    return
  }

  try {
    const res = await api.createOrder({ student_id: currentUser.value.student_id, items })
    if (res.success) {
      ElMessage.success(`订单提交成功，总价 ¥${res.total_price}`)
      cartItems.value = {}
      loadProfile()
      loadOrders()
      loadMeals()
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('订单提交失败')
  }
}

const showRatingDialog = (order) => {
  ratingForm.value = { order_id: order.id, meal_id: order.meal_id, rating: 5, comment: '' }
  ratingDialogVisible.value = true
}

const submitRating = async () => {
  try {
    const res = await api.addRating(ratingForm.value)
    if (res.success) {
      ElMessage.success('评价成功')
      ratingDialogVisible.value = false
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('评价提交失败')
  }
}

const handleApprove = async (id) => {
  await api.approveStudent(id)
  ElMessage.success('已通过审核')
  loadStudents()
}

const handleReject = async (id) => {
  await api.rejectStudent(id)
  ElMessage.success('已拒绝')
  loadStudents()
}

const handleDeleteStudent = async (id) => {
  try {
    await api.deleteStudent(id)
    ElMessage.success('删除成功')
    loadStudents()
  } catch (e) {
    ElMessage.error('删除失败')
  }
}

const confirmDeleteStudent = async (id) => {
  await ElMessageBox.confirm('确定要删除该学生吗？此操作不可恢复。', '确认删除', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  await handleDeleteStudent(id)
}

const showRechargeDialog = (student) => {
  rechargeForm.value = { student_id: student.student_id, name: student.name, amount: 100 }
  rechargeDialogVisible.value = true
}

const handleRecharge = async () => {
  try {
    await api.rechargeBalance(rechargeForm.value)
    ElMessage.success('充值成功')
    rechargeDialogVisible.value = false
    loadStudents()
  } catch (e) {
    ElMessage.error('充值失败')
  }
}

const showMealDialog = (meal = null) => {
  editingMeal.value = meal
  if (meal) {
    mealForm.value = { ...meal }
  } else {
    mealForm.value = { name: '', group_name: '荤菜组', price: 0, stock: 100, description: '', image: '' }
  }
  mealDialogVisible.value = true
}

const handleMealImageUpload = async (options) => {
  const { file, onSuccess, onError } = options
  try {
    const res = await api.uploadImage(file)
    if (res.success) {
      mealForm.value.image = res.url
      ElMessage.success('图片上传成功')
      if (onSuccess) onSuccess(res)
    } else {
      ElMessage.error(res.message)
      if (onError) onError(res.message)
    }
  } catch (e) {
    ElMessage.error('图片上传失败')
    if (onError) onError(e.message)
  }
}

const saveMeal = async () => {
  try {
    if (editingMeal.value?.id) {
      await api.updateMeal(editingMeal.value.id, mealForm.value)
      ElMessage.success('更新成功')
    } else {
      await api.addMeal(mealForm.value)
      ElMessage.success('添加成功')
    }
    mealDialogVisible.value = false
    loadAllMeals()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

const handleDeleteMeal = async (id) => {
  await api.deleteMeal(id)
  ElMessage.success('删除成功')
  loadAllMeals()
}

// 充值申请相关
const submitRechargeApply = async () => {
  if (!rechargeApplyForm.value.amount || rechargeApplyForm.value.amount <= 0) {
    ElMessage.warning('请输入有效的充值金额')
    return
  }
  try {
    const res = await api.applyRecharge({
      student_id: currentUser.value.student_id,
      amount: rechargeApplyForm.value.amount,
      method: rechargeApplyForm.value.method
    })
    if (res.success) {
      ElMessage.success('充值申请提交成功，等待管理员审核')
      rechargeApplyForm.value = { amount: 100, method: 'wechat' }
      loadRechargeHistory()
      loadProfile()
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('提交失败')
  }
}

const loadRechargeHistory = async () => {
  const res = await api.getRechargeHistory(currentUser.value.student_id)
  if (res.success) {
    rechargeHistory.value = res.recharges
  }
}

const loadRechargeApplications = async () => {
  const res = await api.getRechargeApplications()
  if (res.success) {
    pendingRecharges.value = res.recharges
  }
}

const loadAllRatings = async () => {
  const res = await api.getAllRatings()
  if (res.success) {
    allRatings.value = res.ratings
  }
}

const startRechargeRefresh = () => {
  if (rechargeRefreshTimer) return
  rechargeRefreshTimer = setInterval(() => {
    loadRechargeApplications()
  }, 5000)
}

const stopRechargeRefresh = () => {
  if (rechargeRefreshTimer) {
    clearInterval(rechargeRefreshTimer)
    rechargeRefreshTimer = null
  }
}

const startRatingsRefresh = () => {
  if (ratingsRefreshTimer) return
  loadAllRatings()
  ratingsRefreshTimer = setInterval(() => {
    loadAllRatings()
  }, 5000)
}

const stopRatingsRefresh = () => {
  if (ratingsRefreshTimer) {
    clearInterval(ratingsRefreshTimer)
    ratingsRefreshTimer = null
  }
}

const approveRecharge = async (id) => {
  try {
    const res = await api.approveRecharge(id)
    if (res.success) {
      ElMessage.success('充值已通过')
      loadRechargeApplications()
      loadStudents()
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const rejectRecharge = async (id) => {
  try {
    const res = await api.rejectRecharge(id)
    if (res.success) {
      ElMessage.success('充值已拒绝')
      loadRechargeApplications()
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const deleteRecharge = async (id) => {
  try {
    const res = await api.deleteRecharge(id)
    if (res.success) {
      ElMessage.success('充值记录已删除')
      loadRechargeApplications()
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {
    ElMessage.error('删除失败')
  }
}

// 初始化
onMounted(() => {
  const user = sessionStorage.getItem('canteen_user')
  const admin = sessionStorage.getItem('canteen_admin')
  const savedMenu = sessionStorage.getItem('canteen_active_menu')
  if (user) {
    currentUser.value = JSON.parse(user)
    isAdmin.value = false
    isLoggedIn.value = true
    activeMenu.value = savedMenu || 'home'
    loadProfile()
    loadOrders()
    loadMealGroups()
    loadRechargeHistory()
  } else if (admin) {
    currentUser.value = JSON.parse(admin)
    isAdmin.value = true
    isLoggedIn.value = true
    activeMenu.value = savedMenu || 'home'
    loadStudents()
    loadAllMeals()
    loadMealGroups()
    loadMealStats()
    loadRechargeApplications()
  }
  loadMealGroups()
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Microsoft YaHei', 'PingFang SC', -apple-system, BlinkMacSystemFont, sans-serif;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
  min-height: 100vh;
}

.app-container {
  min-height: 100vh;
}

.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 0 30px;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0;
}

.header h2 {
  color: #fff;
  font-size: 22px;
  font-weight: 600;
  letter-spacing: 2px;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.user-info .user-name {
  color: #fff;
  font-size: 15px;
  font-weight: 500;
  padding: 6px 14px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  backdrop-filter: blur(10px);
}

.user-avatar {
  cursor: pointer;
  transition: transform 0.3s ease;
}

.user-avatar:hover {
  transform: scale(1.1);
}

.user-avatar :deep(.el-avatar) {
  border: 3px solid rgba(255, 255, 255, 0.5);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.profile-header {
  display: flex;
  justify-content: center;
  padding: 20px 0 30px;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 20px;
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.avatar-section :deep(.el-avatar) {
  border: 4px solid #fff;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
}

.avatar-uploader {
  margin-top: 5px;
}

.avatar-uploader :deep(.el-button) {
  font-size: 13px;
}

.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  padding: 40px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  width: 420px;
  background: #fff;
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
  overflow: hidden;
}

.login-card h2 {
  text-align: center;
  color: #333;
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 30px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.login-card :deep(.el-form) {
  padding: 0 20px;
}

.login-card :deep(.el-form-item) {
  margin-bottom: 20px;
}

.login-card :deep(.el-form-item__content) {
  width: 100%;
}

.login-card :deep(.el-input) {
  width: 100%;
}

.switch-link {
  text-align: center;
  margin-top: 20px;
}

.main-content {
  padding: 30px;
  padding-top: 140px;
  max-width: 1400px;
  margin: 0 auto;
}

.page {
  background: #fff;
  padding: 30px;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}

.page h2 {
  color: #333;
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 25px;
  padding-bottom: 15px;
  border-bottom: 3px solid #667eea;
  display: inline-block;
}

.stat-value {
  font-size: 36px;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.meal-card {
  margin-bottom: 24px;
  text-align: center;
  border-radius: 16px;
  transition: all 0.3s ease;
  overflow: hidden;
  border: none;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.06);
}

.meal-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.15);
}

.meal-image {
  width: 100px;
  height: 100px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40px;
  margin: 20px auto 15px;
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
}

.meal-name {
  font-size: 20px;
  font-weight: 600;
  color: #333;
}

.meal-group {
  color: #888;
  font-size: 13px;
  margin-top: 5px;
}

.meal-price {
  color: #f56c6c;
  font-size: 24px;
  font-weight: 700;
  margin: 10px 0;
}

.meal-stock {
  color: #67c23a;
  font-size: 12px;
  background: #f0f9ff;
  padding: 4px 10px;
  border-radius: 10px;
  display: inline-block;
}

.meal-rating {
  margin: 15px 0;
}

.meal-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
  align-items: center;
  padding: 15px;
  background: #f8f9fa;
}

.cart-panel {
  position: fixed;
  right: 30px;
  bottom: 30px;
  width: 380px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
  overflow: hidden;
  z-index: 1000;
}

.cart-panel :deep(.el-card__header) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
}

.cart-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.cart-item:last-child {
  border-bottom: none;
}

.cart-total {
  text-align: right;
  font-size: 20px;
  font-weight: 700;
  color: #f56c6c;
  padding: 15px 0;
  border-top: 2px solid #f0f0f0;
}

.stat-box {
  padding: 25px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
  border-radius: 12px;
  text-align: center;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.el-table {
  border-radius: 12px;
  overflow: hidden;
}

.el-table :deep(.el-table__header-wrapper) {
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
}

.el-table :deep(.el-table__header th) {
  background: transparent !important;
  color: #666;
  font-weight: 600;
}

.el-card {
  border-radius: 12px;
  border: none;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.06);
}

.el-card :deep(.el-card__header) {
  background: #f8f9fa;
  border-bottom: none;
  font-weight: 600;
}

.el-button {
  border-radius: 8px;
  font-weight: 500;
}

.el-button--primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.el-button--primary:hover {
  background: linear-gradient(135deg, #5568d3 0%, #663fa2 100%);
}

.el-menu--horizontal {
  border-bottom: none;
}

.el-menu--horizontal :deep(.el-menu-item) {
  color: rgba(255, 255, 255, 0.9);
  border-bottom: none;
  font-size: 14px;
  font-weight: 500;
}

.el-menu--horizontal :deep(.el-menu-item:hover) {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

.el-menu--horizontal :deep(.el-menu-item.is-active) {
  color: #fff;
  border-bottom: 3px solid #fff;
  background: transparent;
}

.el-dialog {
  border-radius: 16px;
}

.el-dialog :deep(.el-dialog__header) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.el-dialog :deep(.el-dialog__title) {
  color: #fff;
  font-weight: 600;
}

.el-dialog :deep(.el-dialog__headerbtn .el-dialog__close) {
  color: #fff;
}

.el-form-item__label {
  font-weight: 600;
  color: #555;
}

.el-rate {
  font-size: 20px;
}

.el-descriptions {
  background: #f8f9fa;
  border-radius: 12px;
}

.el-descriptions :deep(.el-descriptions__label) {
  color: #666;
  font-weight: 600;
}

.el-tabs :deep(.el-tabs__header) {
  margin-bottom: 20px;
}

.el-tabs :deep(.el-tabs__item.is-active) {
  color: #667eea;
}

.el-tabs :deep(.el-tabs__active-bar) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.el-tag {
  border-radius: 20px;
}

.meal-card :deep(.el-input-number) {
  width: 80px;
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

.badge-style {
  top: -5px;
  right: -10px;
}

.nav-badge {
  position: absolute;
  top: 6px;
  right: 0px;
  background-color: #ef4444;
  color: #fff;
  font-size: 10px;
  font-weight: bold;
  width: 18px;
  height: 18px;
  line-height: 18px;
  border-radius: 50%;
  text-align: center;
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.4);
  animation: badgePulse 2s infinite;
}

@keyframes badgePulse {
  0% {
    box-shadow: 0 2px 8px rgba(239, 68, 68, 0.4);
  }

  50% {
    box-shadow: 0 2px 12px rgba(239, 68, 68, 0.7);
  }

  100% {
    box-shadow: 0 2px 8px rgba(239, 68, 68, 0.4);
  }
}

.page-header {
  position: relative;
  display: inline-block;
}

.pending-badge {
  position: absolute;
  top: -8px;
  right: -20px;
  background-color: #f56c6c;
  color: #fff;
  font-size: 12px;
  padding: 2px 6px;
  border-radius: 10px;
  min-width: 20px;
  text-align: center;
}
</style>
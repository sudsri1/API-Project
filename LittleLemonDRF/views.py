from rest_framework import generics, viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Rating, Category, MenuItem, Cart, Order, OrderItem
from .serializers import (
    RatingSerializer, CategorySerializer, MenuItemSerializer, 
    CartSerializer, OrderSerializer, OrderItemSerializer
)
from .permissions import IsManager, IsDeliveryStaff, IsCustomer
from django.contrib.auth.models import User, Group
from rest_framework.viewsets import ModelViewSet


class RatingsView(generics.ListCreateAPIView):
    queryset = Rating.objects.all()
    serializer_class = RatingSerializer
    def get_permissions(self):
        if(self.request.method == 'GET'):
            return []
        return [IsAuthenticated()]


class CategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Category objects.
    - GET: List all categories (public)
    - POST: Create category (admin only)
    - PUT/PATCH: Update category (admin only)
    - DELETE: Delete category (admin only)
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return []
        return [IsAdminUser()]


class MenuItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet for MenuItem objects.
    - GET: List menu items with filtering, sorting, pagination (public)
    - POST: Create menu item (admin only)
    - PUT/PATCH: Update menu item (admin/manager)
    - DELETE: Delete menu item (admin only)
    """
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'featured']
    search_fields = ['title']
    ordering_fields = ['price', 'title']
    ordering = ['title']
    pagination_class = None

    def get_permissions(self):
        if self.request.method == 'GET':
            return []
        if self.request.method in ['PUT', 'PATCH']:
            return [IsAuthenticated()]
        return [IsAdminUser()]

    def perform_create(self, serializer):
        category_id = self.request.data.get('category_id')
        category = Category.objects.get(id=category_id)
        serializer.save(category=category)

    def perform_update(self, serializer):
        category_id = self.request.data.get('category_id')
        if category_id:
            category = Category.objects.get(id=category_id)
            serializer.save(category=category)
        else:
            serializer.save()


class CartViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Cart items.
    - GET: List current user's cart (authenticated only)
    - POST: Add item to cart (authenticated only)
    - DELETE: Remove item from cart (authenticated only)
    """
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=False, methods=['delete'])
    def clear_cart(self, request):
        """Clear all items from user's cart"""
        Cart.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class OrderViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Orders.
    - GET: List orders (filtered by role)
      * Customers: their own orders
      * Managers: all orders
      * Delivery: orders assigned to them
    - POST: Create order (customers only)
    - PUT/PATCH: Update order (managers only)
    - DELETE: Delete order (managers only)
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [OrderingFilter]
    ordering_fields = ['date', 'status']
    ordering = ['-date']

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='manager').exists():
            return Order.objects.all()
        elif user.groups.filter(name='delivery').exists():
            return Order.objects.filter(delivery_crew=user)
        else:
            return Order.objects.filter(user=user)

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        elif self.request.method in ['PUT', 'PATCH']:
            return [IsManager()]
        elif self.request.method == 'POST':
            return [IsAuthenticated()]
        elif self.request.method == 'DELETE':
            return [IsManager()]
        return [IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        """Create order from user's cart"""
        user = request.user
        cart_items = Cart.objects.filter(user=user)
        
        if not cart_items.exists():
            return Response(
                {'error': 'Cart is empty'},
                status=status.HTTP_400_BAD_REQUEST
            )

        total = sum(item.price for item in cart_items)
        
        order = Order.objects.create(
            user=user,
            total=total,
            status='Pending'
        )

        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                menuitem=cart_item.menuitem,
                quantity=cart_item.quantity,
                unit_price=cart_item.unit_price,
                price=cart_item.price
            )

        cart_items.delete()
        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def perform_update(self, serializer):
        delivery_crew_id = self.request.data.get('delivery_crew_id')
        if delivery_crew_id:
            delivery_crew = User.objects.get(id=delivery_crew_id)
            serializer.save(delivery_crew=delivery_crew)
        else:
            serializer.save()


class OrderItemViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for OrderItems.
    - GET: List order items (read-only)
    """
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='manager').exists():
            return OrderItem.objects.all()
        elif user.groups.filter(name='delivery').exists():
            return OrderItem.objects.filter(order__delivery_crew=user)
        else:
            return OrderItem.objects.filter(order__user=user)


class UserGroupViewSet(viewsets.ViewSet):
    """
    ViewSet for managing user group assignments.
    - POST /users/{user_id}/groups/{group_name}/: Add user to group (admin/manager)
    - DELETE /users/{user_id}/groups/{group_name}/: Remove user from group (admin/manager)
    - GET /groups/{group_name}/users/: List users in group (admin only)
    """
    
    @action(detail=False, methods=['post'], permission_classes=[IsAdminUser])
    def assign_to_group(self, request):
        """Assign user to group"""
        user_id = request.data.get('user_id')
        group_name = request.data.get('group_name')
        
        try:
            user = User.objects.get(id=user_id)
            group = Group.objects.get(name=group_name)
            user.groups.add(group)
            return Response(
                {'message': f'User {user.username} added to {group_name} group'},
                status=status.HTTP_200_OK
            )
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        except Group.DoesNotExist:
            return Response({'error': 'Group not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['post'], permission_classes=[IsAdminUser])
    def remove_from_group(self, request):
        """Remove user from group"""
        user_id = request.data.get('user_id')
        group_name = request.data.get('group_name')
        
        try:
            user = User.objects.get(id=user_id)
            group = Group.objects.get(name=group_name)
            user.groups.remove(group)
            return Response(
                {'message': f'User {user.username} removed from {group_name} group'},
                status=status.HTTP_200_OK
            )
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        except Group.DoesNotExist:
            return Response({'error': 'Group not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'], permission_classes=[IsAdminUser])
    def list_group_members(self, request):
        """List all members of a specific group"""
        group_name = request.query_params.get('group_name')
        
        if not group_name:
            return Response({'error': 'group_name parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            group = Group.objects.get(name=group_name)
            users = group.user_set.all().values('id', 'username', 'email', 'first_name', 'last_name')
            return Response({'group': group_name, 'users': users}, status=status.HTTP_200_OK)
        except Group.DoesNotExist:
            return Response({'error': 'Group not found'}, status=status.HTTP_404_NOT_FOUND)
